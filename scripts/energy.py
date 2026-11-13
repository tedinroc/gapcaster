#!/usr/bin/env python3
"""Energy per phase of a benchmark round (docs/eval-protocol.md section 3.8). Standard library only.

Inputs in the round folder:
  card0.csv, card1.csv  `xpu-smi dump --device N --metrics 1,18 --interval 1 --date` (card-domain power, W)
  rapl.csv              epoch,pkg0_uj,pkg1_uj,dram0_uj,dram1_uj every ~2 s; a first line '#max,...' gives the
                        wrap range of each counter (max_energy_range_uj)
  phases.tsv            name<TAB>start|end<TAB>epoch[<TAB>content_seconds<TAB>idle_phase]
Card energy integrates power.draw (which xpu-smi computes from the card's energy counter) over the phase
(trapezoid on 1 s samples). CPU energy is the RAPL counter difference, corrected for wrap. Net energy
subtracts the matching "models loaded, idle" phase's mean power times the phase length.
A phase whose card samples or RAPL readings cover less than 95% of it gets no Wh figures (None) and a
"warning" instead: the energy is reported as missing, never as a smaller number. A card log that parses to
no sample at all is an error.
Usage: energy.py ROUND_DIR  -> prints a table, writes energy.json
"""
import csv
import datetime as dt
import json
import sys
from pathlib import Path

MIN_COVER = 0.95
TS_FORMAT = "%Y/%m/%d %H:%M:%S.%f"       # xpu-smi dump --date, e.g. 2026/11/13 02:50:17.510 (UTC on the host)


def card_series(path):
    out, first_bad = [], None
    with open(path) as f:
        for row in csv.reader(f):
            if len(row) < 3 or not row[0].strip()[:1].isdigit():
                continue
            try:
                t = dt.datetime.strptime(row[0].strip(), TS_FORMAT).replace(tzinfo=dt.timezone.utc).timestamp()
                out.append((t, float(row[2])))
            except ValueError:
                first_bad = first_bad or ",".join(row)
                continue
    if not out:
        raise ValueError(f"{Path(path).name}: no power sample parsed (expected '{TS_FORMAT}, device, W, MiB'; "
                         f"first unparsed line: {first_bad!r})")
    return out


def integrate(series, t0, t1):
    """Trapezoid of (t, W) over [t0, t1], interpolating at the edges. Returns (joules, covered_seconds); a gap of
    10 s or more between samples is not integrated and does not count as covered."""
    pts = [(t, w) for t, w in series if t0 <= t <= t1]
    before = [p for p in series if p[0] < t0][-1:]
    after = [p for p in series if p[0] > t1][:1]
    def interp(a, b, t):
        (ta, wa), (tb, wb) = a, b
        return wa + (wb - wa) * (t - ta) / (tb - ta) if tb > ta else wa
    if before and pts:
        pts.insert(0, (t0, interp(before[0], pts[0], t0)))
    if after and pts:
        pts.append((t1, interp(pts[-1], after[0], t1)))
    j = sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(pts, pts[1:]) if b[0] - a[0] < 10)
    covered = sum(b[0] - a[0] for a, b in zip(pts, pts[1:]) if b[0] - a[0] < 10)
    return j, covered


def rapl(path):
    rows, wrap = [], None
    for line in open(path):
        line = line.strip()
        if line.startswith("#max"):
            try:
                wrap = [int(x) for x in line.split(",")[1:]]
            except ValueError:          # an unreadable wrap line: RAPL is reported as missing, card energy still works
                wrap = None
            continue
        parts = line.split(",")
        try:
            rows.append((float(parts[0]), [int(x) for x in parts[1:]]))
        except ValueError:
            continue
    return rows, wrap


def rapl_joules(rows, wrap, t0, t1):
    """Joules per RAPL domain over [t0, t1] and the share of the phase the readings span (the span between the
    first and last reading inside the phase plus one reading interval, at most 1)."""
    sel = [r for r in rows if t0 <= r[0] <= t1]
    if len(sel) < 2 or not wrap:
        return None, 0.0
    tot = [0] * len(sel[0][1])
    for (ta, a), (tb, b) in zip(sel, sel[1:]):
        for i, (x, y) in enumerate(zip(a, b)):
            d = y - x
            if d < 0:
                d += wrap[i]
            tot[i] += d
    span = sel[-1][0] - sel[0][0]
    steps = sorted(b[0] - a[0] for a, b in zip(sel, sel[1:]))
    cover = min(1.0, (span + steps[len(steps) // 2]) / (t1 - t0)) if t1 > t0 else 0.0
    scale = (t1 - t0) / span if span > 0 else 1.0     # the counters are read every ~2 s; scale to the phase
    return [x * scale / 1e6 for x in tot], cover


def main(d):
    d = Path(d)
    c0, c1 = card_series(d / "card0.csv"), card_series(d / "card1.csv")
    rows, wrap = rapl(d / "rapl.csv")
    starts, ends, meta = {}, {}, {}
    for line in open(d / "phases.tsv"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 3:
            continue
        if p[1] == "start":
            starts[p[0]] = float(p[2])
        else:
            ends[p[0]] = float(p[2])
            if len(p) >= 5:
                meta[p[0]] = (float(p[3]) if p[3] else None, p[4] or None)
    res = {}
    for name, t0 in starts.items():
        t1 = ends.get(name)
        if t1 is None:
            continue
        secs = t1 - t0
        j0, cov0 = integrate(c0, t0, t1)
        j1, cov1 = integrate(c1, t0, t1)
        r, rcov = rapl_joules(rows, wrap, t0, t1)
        r = r or [None] * 4
        cpu = (r[0] or 0) + (r[1] or 0) if r[0] is not None else None
        dram = (r[2] or 0) + (r[3] or 0) if r[2] is not None else None
        tot = j0 + j1 + (cpu or 0)
        cover = {"card0": round(cov0 / secs, 3) if secs > 0 else 0.0, "card1": round(cov1 / secs, 3) if secs > 0 else 0.0,
                 "rapl": round(rcov, 3)}
        x = {"seconds": round(secs, 1), "card0_J": round(j0), "card1_J": round(j1),
             "cpu_packages_J": None if cpu is None else round(cpu), "dram_J": None if dram is None else round(dram),
             "cards_plus_cpu_J": round(tot), "mean_W": round(tot / secs, 1),
             "card0_W": round(j0 / secs, 1), "card1_W": round(j1 / secs, 1),
             "cpu_W": None if cpu is None else round(cpu / secs, 1), "dram_W": None if dram is None else round(dram / secs, 1),
             "coverage": cover}
        low = [k for k, v in cover.items() if v < MIN_COVER]
        if low:
            x["warning"] = f"samples cover less than {MIN_COVER:.0%} of the phase ({', '.join(low)}): energy missing"
        res[name] = x
    for name, (content, idle) in meta.items():
        if name not in res or not content:
            continue
        x = res[name]
        x["content_seconds"] = content
        cm = content / 60
        if "warning" in x:
            for k in ("Wh_per_content_minute", "Wh_per_content_minute_with_dram", "card0_Wh_per_content_minute",
                      "net_Wh_per_content_minute", "card0_net_Wh_per_content_minute"):
                x[k] = None
            continue
        x["Wh_per_content_minute"] = round(x["cards_plus_cpu_J"] / 3600 / cm, 3)
        x["Wh_per_content_minute_with_dram"] = round((x["cards_plus_cpu_J"] + (x["dram_J"] or 0)) / 3600 / cm, 3)
        x["card0_Wh_per_content_minute"] = round(x["card0_J"] / 3600 / cm, 3)
        if idle and idle in res and "warning" not in res[idle]:
            net = x["cards_plus_cpu_J"] - res[idle]["mean_W"] * x["seconds"]
            x["net_Wh_per_content_minute"] = round(net / 3600 / cm, 3)
            x["card0_net_Wh_per_content_minute"] = round((x["card0_J"] - res[idle]["card0_W"] * x["seconds"]) / 3600 / cm, 3)
            x["idle_phase"] = idle
    (d / "energy.json").write_text(json.dumps(res, indent=1))
    print(f"{'phase':<16}{'s':>7}{'card0 W':>9}{'card1 W':>9}{'CPU W':>8}{'DRAM W':>8}{'Wh/cmin':>9}{'net':>8}{'card0':>8}")
    for k, x in res.items():
        print(f"{k:<16}{x['seconds']:>7}{x['card0_W']:>9}{x['card1_W']:>9}{str(x['cpu_W']):>8}{str(x['dram_W']):>8}"
              f"{str(x.get('Wh_per_content_minute', '')):>9}{str(x.get('net_Wh_per_content_minute', '')):>8}"
              f"{str(x.get('card0_Wh_per_content_minute', '')):>8}" + (f"  WARNING {x['warning']}" if "warning" in x else ""))


if __name__ == "__main__":
    main(sys.argv[1])
