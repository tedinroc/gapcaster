"""Studio: several Stations working through a queue of films, and Rush for the last one.

A Station is one card with its own model server and its own socket's cores and memory. Films wait as
job files in DIR/pending/. Each Station takes the next one with an atomic rename into DIR/running/ (two
Stations, or two queue processes, can never take the same film), runs it as a separate `gapcaster run`
process pinned to its card (ZE_AFFINITY_MASK) and cores (numactl), and moves the job file to DIR/done/
or DIR/failed/. Its model calls go to its own server first and to the other Stations' servers only while
its own is broken or offline (llm.Router with route "pin"), so a server taken offline mid-queue does not
fail its film. When one film is left and every other Station is idle, that film runs in Rush mode: its
calls are spread over every server (route "spread", concurrency times the number of servers).

Job file (JSON): {"video": "...", "out": "...", "args": ["--cast", "...", ...]}.
"""
import json
import os
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Station:
    card: int           # Level Zero index (ZE_AFFINITY_MASK, with ZE_ENABLE_PCI_ID_DEVICE_ORDER=1)
    url: str            # its own model server
    cpus: str = ""      # numactl --physcpubind; empty: not pinned
    mems: str = ""      # numactl --membind

    @classmethod
    def parse(cls, spec: str) -> "Station":
        """CARD|URL[|CPUS[|MEMS]], e.g. 1|http://127.0.0.1:8001/v1|102-171,274-343|2,3"""
        parts = spec.split("|")
        if len(parts) < 2:
            raise ValueError(f"station spec {spec!r}: expected CARD|URL[|CPUS[|MEMS]]")
        return cls(int(parts[0]), parts[1], *(parts[2:4]))


def enqueue(root, video, out, args=(), name=None) -> Path:
    pending = Path(root) / "pending"
    pending.mkdir(parents=True, exist_ok=True)
    name = name or Path(out).name
    path = pending / f"{name}.json"
    tmp = pending / f".{name}.tmp"
    tmp.write_text(json.dumps({"video": str(video), "out": str(out), "args": list(args)}, indent=1))
    os.replace(tmp, path)        # appears whole or not at all
    return path


class Queue:
    def __init__(self, root, stations, concurrency: int = 16, rush: bool = True, extra=(), heartbeat: float = 60.0,
                 poll: float = 2.0, log=print, runner=None):
        self.root = Path(root)
        self.dirs = {k: self.root / k for k in ("pending", "running", "done", "failed", "status", "logs")}
        for d in self.dirs.values():
            d.mkdir(parents=True, exist_ok=True)
        self.stations, self.concurrency, self.rush = list(stations), concurrency, rush
        self.extra, self.heartbeat, self.poll, self.log = list(extra), heartbeat, poll, log
        self.runner = runner or self._run_process
        self.lock = threading.Lock()
        self.busy = {st.card: None for st in self.stations}
        self.results = []

    # --- taking a film ---------------------------------------------------------------------------
    def claim(self, st: Station):
        """(job path in running/, rush) or None when nothing is pending."""
        with self.lock:
            pending = sorted(self.dirs["pending"].glob("*.json"))
            others_idle = all(self.busy[o.card] is None for o in self.stations if o is not st)
            for p in pending:
                dst = self.dirs["running"] / f"{p.stem}.card{st.card}.json"
                try:
                    os.rename(p, dst)    # atomic: if another Station or queue process took it, this fails
                except FileNotFoundError:
                    continue
                rush = self.rush and len(self.stations) > 1 and len(pending) == 1 and others_idle
                self.busy[st.card] = (dst, rush)
                return dst, rush
            return None

    def command(self, job: Path, st: Station, rush: bool):
        spec = json.loads(job.read_text())
        urls = [st.url] + [o.url for o in self.stations if o is not st]
        args = [sys.executable, "-m", "gapcaster.cli", "run", spec["video"], "--out", spec["out"],
                "--backend", "openai", "--base-url", ",".join(urls),
                "--concurrency", str(self.concurrency * (len(urls) if rush else 1))]
        if len(urls) > 1:
            args += ["--route", "spread" if rush else "pin"]
        args += self.extra + list(spec.get("args", []))
        if st.cpus:
            args = ["numactl", f"--physcpubind={st.cpus}"] + ([f"--membind={st.mems}"] if st.mems else []) + args
        env = dict(os.environ, ZE_AFFINITY_MASK=str(st.card), ZE_ENABLE_PCI_ID_DEVICE_ORDER="1")
        return args, env, spec

    @staticmethod
    def _run_process(args, env, logfile) -> int:
        with open(logfile, "w") as f:
            return subprocess.run(args, env=env, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL).returncode

    # --- a Station's loop -----------------------------------------------------------------------
    def _beat(self, st, state):
        path = self.dirs["status"] / f"card{st.card}.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(state, card=st.card, beat=time.time())))
        os.replace(tmp, path)

    def work(self, st: Station):
        while True:
            got = self.claim(st)
            if got is None:
                with self.lock:
                    idle = all(v is None for v in self.busy.values())
                if idle and not any(self.dirs["pending"].glob("*.json")):
                    self._beat(st, {"job": None, "state": "finished"})
                    return
                self._beat(st, {"job": None, "state": "idle"})
                time.sleep(self.poll)
                continue
            job, rush = got
            args, env, spec = self.command(job, st, rush)
            name = job.name.split(".card")[0]
            mode = "rush" if rush else "station"
            t0 = time.time()
            self.log(f"[studio] card {st.card}: {name} ({mode})")
            state = {"job": name, "state": "running", "mode": mode, "since": t0}
            stop = threading.Event()

            def beat():
                while not stop.wait(self.heartbeat):
                    self._beat(st, state)
            self._beat(st, state)
            beater = threading.Thread(target=beat, daemon=True)
            beater.start()
            try:
                rc = self.runner(args, env, self.dirs["logs"] / f"{name}.log")
            except Exception as e:  # noqa: BLE001 - a film that cannot even start is a failed film
                self.log(f"[studio] card {st.card}: {name} could not start: {e}")
                rc = -1
            stop.set()
            t1 = time.time()
            dest = self.dirs["done" if rc == 0 else "failed"] / f"{name}.json"
            os.replace(job, dest)
            clip = None
            try:
                clip = json.loads((Path(spec["out"]) / "script.json").read_text())["metrics"]["clip_seconds"]
            except Exception:  # noqa: BLE001 - no script.json (failed film, or a dry run)
                pass
            rec = {"job": name, "card": st.card, "mode": mode, "start": t0, "end": t1, "seconds": round(t1 - t0, 1),
                   "exit": rc, "clip_seconds": clip}
            with self.lock:
                self.results.append(rec)
                self.busy[st.card] = None
            with open(self.root / "queue_log.jsonl", "a") as f:
                f.write(json.dumps(rec) + "\n")
            self.log(f"[studio] card {st.card}: {name} {'done' if rc == 0 else f'FAILED (exit {rc})'} in {t1 - t0:.0f} s")

    def run(self) -> dict:
        t0 = time.time()
        threads = [threading.Thread(target=self.work, args=(st,), daemon=True) for st in self.stations]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        wall = time.time() - t0
        done = [r for r in self.results if r["exit"] == 0]
        content = sum(r["clip_seconds"] or 0 for r in done)
        summary = {"stations": len(self.stations), "films_done": len(done), "films_failed": len(self.results) - len(done),
                   "wall_seconds": round(wall, 1), "content_seconds": round(content, 1),
                   "content_minutes_per_wall_minute": round(content / wall, 2) if wall else None,
                   "films": sorted(self.results, key=lambda r: r["start"])}
        (self.root / "queue_summary.json").write_text(json.dumps(summary, indent=1))
        return summary
