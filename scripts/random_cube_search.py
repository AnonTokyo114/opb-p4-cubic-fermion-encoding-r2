#!/usr/bin/env python3
"""Randomized search over commutation-valid cube-register tables.

The last step in finding the r=2 encoding was to randomize the backtracking
order of `cube_pauli_search.py` and test each candidate's full plaquette signs
with the task-provided `check.py`. The first seed that gave a fully valid
encoding (seed 0) is the table embedded in `scripts/make_fermion_r2.py`.

Usage:
    python scripts/random_cube_search.py [start_seed] [trials]

The official `check.py` is read from `task_package/check.py` by default; set
CHECK_PY to override. Candidate outputs go to `submission_candidates/`.
"""
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

from cube_pauli_search import ADJ, fmt, paulis

ROOT = Path(__file__).resolve().parents[1]
CHECK = Path(os.environ.get("CHECK_PY", ROOT / "task_package" / "check.py")).resolve()
N = 12
P = paulis(4, 2)


def random_solution(rng):
    vals = list(range(len(P)))
    rng.shuffle(vals)
    order = list(range(N))
    rng.shuffle(order)
    assign = {}
    nodes = [0]

    def dfs(k):
        nodes[0] += 1
        if nodes[0] > 200000:
            return False
        if k == N:
            return True
        i = order[k]
        dom = [pi for pi in vals if all(comm_ok(P[pi], P[assign[j]], ADJ[i][j]) for j in assign)]
        rng.shuffle(dom)
        for pi in dom:
            assign[i] = pi
            if dfs(k + 1):
                return True
            del assign[i]
        return False

    if dfs(0):
        return {i: P[assign[i]] for i in range(N)}
    return None


def comm_ok(a, b, expected):
    return (((a[0] & b[1]).bit_count() + (a[1] & b[0]).bit_count()) & 1) == expected


def table_of(sol):
    return [fmt(sol[i], 4) for i in range(N)]


def test_table(table):
    import make_fermion_r2 as m

    m.TABLE = table
    enc = m.build()
    d = ROOT / "submission_candidates" / "candidate"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "encoding.json", "w", encoding="utf-8") as f:
        json.dump(enc, f, separators=(",", ":"))
    r = subprocess.run([sys.executable, str(CHECK), str(d)], capture_output=True, text=True, timeout=120)
    return r.stdout.strip(), d


if __name__ == "__main__":
    if not CHECK.exists():
        raise SystemExit(f"check.py not found at {CHECK}; put the task package in task_package/ or set CHECK_PY")
    seed0 = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    trials = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    seen = set()
    good = 0
    out_log = ROOT / "candidate_tables.jsonl"
    for s in range(seed0, seed0 + trials * 50):
        rng = random.Random(s)
        t0 = time.time()
        sol = random_solution(rng)
        if sol is None:
            continue
        table = table_of(sol)
        key = tuple(table)
        if key in seen:
            continue
        seen.add(key)
        out, d = test_table(table)
        ok = '"valid": true' in out
        print("seed", s, "t", round(time.time() - t0, 2), "VALID" if ok else "fail", out[:300].replace("\n", " "), flush=True)
        if ok:
            print("TABLE", table, flush=True)
            good += 1
            with open(out_log, "a", encoding="utf-8") as f:
                f.write(json.dumps({"table": table, "out": out}) + "\n")
            if good >= 5:
                break
        if len(seen) >= 20:
            break
