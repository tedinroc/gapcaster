"""Queue mode: Stations taking films from a shared folder (gapcaster.studio), with a fake runner."""
import json
import threading
import time

from gapcaster.studio import Queue, Station, enqueue

S0 = Station(0, "http://127.0.0.1:8000/v1", "16-85,188-257", "0,1")
S1 = Station(1, "http://127.0.0.1:8001/v1", "102-171,274-343", "2,3")


class Runner:
    """Pretends to run `gapcaster run`: sleeps per film, writes a script.json, records each call."""

    def __init__(self, seconds=0.05, fail=()):
        self.seconds, self.fail, self.calls, self.lock = seconds, set(fail), [], threading.Lock()

    def __call__(self, args, env, logfile):
        out = args[args.index("--out") + 1]
        name = out.rsplit("/", 1)[-1]
        with self.lock:
            self.calls.append({"name": name, "args": args, "card": env["ZE_AFFINITY_MASK"]})
        secs = self.seconds(name) if callable(self.seconds) else self.seconds
        time.sleep(secs)
        if name in self.fail:
            return 1
        import pathlib
        p = pathlib.Path(out)
        p.mkdir(parents=True, exist_ok=True)
        (p / "script.json").write_text(json.dumps({"metrics": {"clip_seconds": 60.0}}))
        return 0


def films(root, tmp_path, n):
    for i in range(n):
        enqueue(root, f"/media/f{i}.mov", tmp_path / "out" / f"f{i}")


def test_each_film_is_taken_once_and_both_stations_work(tmp_path):
    root = tmp_path / "q"
    films(root, tmp_path, 6)
    run = Runner(0.05)
    s = Queue(root, [S0, S1], poll=0.01, log=lambda m: None, runner=run).run()
    names = sorted(c["name"] for c in run.calls)
    assert names == [f"f{i}" for i in range(6)]
    assert {c["card"] for c in run.calls} == {"0", "1"}
    assert s["films_done"] == 6 and s["films_failed"] == 0 and s["content_seconds"] == 360.0
    assert len(list((root / "done").glob("*.json"))) == 6 and not list((root / "pending").glob("*.json"))
    assert json.loads((root / "status" / "card0.json").read_text())["state"] == "finished"


def test_two_queue_processes_never_take_the_same_film(tmp_path):
    root = tmp_path / "q"
    films(root, tmp_path, 10)
    run = Runner(0.02)
    qs = [Queue(root, [S0], poll=0.01, log=lambda m: None, runner=run, rush=False),
          Queue(root, [S1], poll=0.01, log=lambda m: None, runner=run, rush=False)]
    ts = [threading.Thread(target=q.run) for q in qs]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    names = [c["name"] for c in run.calls]
    assert sorted(names) == sorted(set(names)) and len(names) == 10


def test_the_last_film_runs_in_rush_mode_only_when_the_others_are_idle(tmp_path):
    root = tmp_path / "q"
    enqueue(root, "/media/only.mov", tmp_path / "out" / "only")
    run = Runner(0.05)
    Queue(root, [S0, S1], poll=0.01, log=lambda m: None, runner=run).run()
    args = run.calls[0]["args"]
    assert args[args.index("--route") + 1] == "spread" and args[args.index("--concurrency") + 1] == "32"
    assert args[args.index("--base-url") + 1].count("http") == 2

    root2 = tmp_path / "q2"
    films(root2, tmp_path, 3)          # f0 long on one card; f2 is the last but the other card is busy
    run2 = Runner(lambda name: 0.4 if name == "f0" else 0.05)
    Queue(root2, [S0, S1], poll=0.01, log=lambda m: None, runner=run2).run()
    modes = {c["name"]: c["args"][c["args"].index("--route") + 1] for c in run2.calls}
    assert modes["f0"] == "pin" and modes["f2"] == "pin"


def test_a_station_pins_its_card_and_cores_and_falls_back_to_the_other_server(tmp_path):
    root = tmp_path / "q"
    films(root, tmp_path, 2)
    q = Queue(root, [S0, S1], poll=0.01, log=lambda m: None, runner=Runner(), rush=False)
    job, rush = q.claim(S1)
    args, env, _ = q.command(job, S1, rush)
    assert args[:3] == ["numactl", "--physcpubind=102-171,274-343", "--membind=2,3"]
    assert env["ZE_AFFINITY_MASK"] == "1"
    assert args[args.index("--base-url") + 1] == "http://127.0.0.1:8001/v1,http://127.0.0.1:8000/v1"
    assert args[args.index("--route") + 1] == "pin" and args[args.index("--concurrency") + 1] == "16"


def test_a_failed_film_goes_to_failed_and_the_queue_goes_on(tmp_path):
    root = tmp_path / "q"
    films(root, tmp_path, 4)
    s = Queue(root, [S0, S1], poll=0.01, log=lambda m: None, runner=Runner(0.02, fail={"f1"})).run()
    assert s["films_done"] == 3 and s["films_failed"] == 1
    assert (root / "failed" / "f1.json").exists()


def test_station_spec_parsing():
    st = Station.parse("1|http://127.0.0.1:8001/v1|102-171,274-343|2,3")
    assert (st.card, st.url, st.cpus, st.mems) == (1, "http://127.0.0.1:8001/v1", "102-171,274-343", "2,3")
    assert Station.parse("0|http://x/v1").cpus == ""


def test_cli_enqueue_and_route_flags(tmp_path):
    from gapcaster.cli import build_parser, main, run_settings
    main(["enqueue", str(tmp_path / "q"), "/media/a.mov", "--out", str(tmp_path / "out" / "a"), "--", "--cast", "c.yaml"])
    job = json.loads((tmp_path / "q" / "pending" / "a.json").read_text())
    assert job["video"] == "/media/a.mov" and job["args"] == ["--cast", "c.yaml"]
    a = build_parser().parse_args(["run", "v.mov", "--out", "o", "--base-url", "http://x:8000/v1,http://x:8001/v1",
                                   "--route", "pin", "--write-workers", "8"])
    s = run_settings(a)
    assert s.llm_route == "pin" and s.write_workers == 8 and s.llm_base_url.count("http") == 2
