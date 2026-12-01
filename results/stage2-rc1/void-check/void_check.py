#!/usr/bin/env python3
"""Void check (eval-protocol 3.3, heldout-protocol 4): compare every `start` line's argv in attempts.tsv with the
command the tagged script writes for that row, as printed by its --dry-run with the same host settings.
Usage: void_check.py ATTEMPTS_TSV DRYRUN_TXT
Only the logged command is read; no run folder is opened. Exit 0 if every start line matches."""
import re, sys

COMMIT = "32c5e5e47f4291a59aac31be0d79dc576dcfe611"
APP_ID = "sha256:d2c39752fe72a0cb5c55b060af7657d566f3d93a153078e8e92a68833b0e7ff4"

def canon_dry(s):
    return s.replace("\\", "")

def canon_actual(s, n):
    s = s.replace("\\", "")
    s = s.replace(COMMIT, "<git rev-parse HEAD>").replace(APP_ID, "<gapcaster-app:2 id>")
    s = s.replace("/dev/dri/card1", "/dev/dri/cardN").replace("/dev/dri/renderD128", "/dev/dri/renderDN")
    return re.sub(r"-a%s(?![0-9])" % re.escape(n), "-a<n>", s)

expected = {}
for line in open(sys.argv[2], encoding="utf-8"):
    if line.startswith("attempts.tsv <- "):
        f = line.rstrip("\n")[len("attempts.tsv <- "):].split("\t")
        expected.setdefault(f[1], set()).add(canon_dry(f[5]))

bad = 0; seen = 0
for line in open(sys.argv[1], encoding="utf-8"):
    if line.startswith("#"): continue
    f = line.rstrip("\n").split("\t")
    if len(f) < 6 or f[3] != "start": continue
    seen += 1
    n, key, argv = f[0], f[1], f[5]
    ok = canon_actual(argv, n) in expected.get(key, set())
    bad += not ok
    print(f"attempt {n}\t{key}\tslot {f[2]}\t{f[4]}\t{'same as dry run' if ok else 'DIFFERS from dry run'}")
print(f"{seen} start lines, {bad} differ")
sys.exit(1 if bad else 0)
