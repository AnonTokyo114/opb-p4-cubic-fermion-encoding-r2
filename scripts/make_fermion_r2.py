#!/usr/bin/env python3
"""Build the r=2 cubic fermion encoding (16 qubits per 2x2x2 cell, 8 modes).

Per cell: 8 site qubits carry the Z vertex operators; two 4-qubit cube registers
(one on each odd cube) carry a sparse weight-2 Pauli on every adjacent edge.
Every edge operator is X_tail Y_head times the cube-register Pauli selected by
TABLE. The table satisfies the cube-edge commutation graph, and the chosen signs
were checked to give a consistent plaquette stabilizer group (no -I).

Usage:
    python scripts/make_fermion_r2.py [output_dir]

The default output directory is submission/ at the repository root.
"""
import json
import sys
from pathlib import Path

from cube_pauli_search import ADJ, EDGES

ROOT = Path(__file__).resolve().parents[1]

CELL = (2, 2, 2)
M = 8


def qv(s):
    return 4 * s[0] + 2 * s[1] + s[2]


ODD_LOCAL = [(0, 0, 0), (1, 1, 1)]


def qcube(C, k):
    ci = ODD_LOCAL.index(tuple(x % 2 for x in C))
    return 8 + ci * 4 + k


# 4-qubit cube-register Paulis for the 12 cube edges (weight <= 2 each).
# Edge order: axis x with (y,z)=00,01,10,11; axis y with (x,z)=00,01,10,11;
# axis z with (x,y)=00,01,10,11. Found by scripts/cube_pauli_search.py and
# selected by running the official checker over candidate tables.
TABLE = [
    "ZIIY", "IYYI", "YIIX", "IXZI",
    "YIIY", "IXYI", "ZIIX", "IYZI",
    "IIZX", "ZYII", "YXII", "IIYY",
]


def comm_str(a, b):
    return sum(1 for p, q in zip(a, b) if p != "I" and q != "I" and p != q) % 2


# Verify that the table realizes the cube-edge commutation graph.
for i in range(12):
    for j in range(12):
        assert comm_str(TABLE[i], TABLE[j]) == ADJ[i][j], (i, j, TABLE[i], TABLE[j])


def cell_of(C):
    return tuple(x // 2 for x in C)


def mul_ops(ops):
    """Multiply Pauli templates with exact phase tracking.

    Each op is (sign, [(cell, qubit, pauli), ...]); returns (sign, state)
    where state maps (cell, qubit) to (x_bit, z_bit), dropping identities.
    The final phase is reduced by (e - number_of_Y) mod 4; the product is
    Hermitian, so the remainder must be 0 or 2.
    """
    e = 0
    state = {}
    for sign, ents in ops:
        if sign == -1:
            e = (e + 2) % 4
        for (cell, q, p) in ents:
            key = (cell, q)
            x2, z2 = {"X": (1, 0), "Z": (0, 1), "Y": (1, 1)}[p]
            if p == "Y":
                e = (e + 1) % 4
            x1, z1 = state.get(key, (0, 0))
            e = (e + 2 * z1 * x2) % 4
            nx, nz = x1 ^ x2, z1 ^ z2
            if nx == 0 and nz == 0:
                state.pop(key, None)
            else:
                state[key] = (nx, nz)
    ny = sum(1 for (x, z) in state.values() if x and z)
    r = (e - ny) % 4
    assert r in (0, 2), f"non-hermitian phase {e} {ny}"
    return (-1 if r == 2 else 1), state


def state_to_entries(state):
    out = []
    for (cell, q), (x, z) in sorted(state.items()):
        P = "X" if x and not z else "Z" if z and not x else "Y"
        out.append((cell, q, P))
    return out


def vertex_op_at(g):
    t = tuple(x // 2 for x in g)
    s = tuple(x % 2 for x in g)
    return (1, [(t, qv(s), "Z")])


def edge_op_at(g, d):
    x, y, z = g
    forward = [(y + z) % 2 == 0, (x + z) % 2 == 0, (x + y) % 2 == 0][d]
    eg = tuple(g[i] + (1 if i == d else 0) for i in range(3))
    if forward:
        tail, head = g, eg
        sign = 1
    else:
        tail, head = eg, g
        sign = -1
    ent = []
    for site, P in ((tail, "X"), (head, "Y")):
        t = tuple(a // 2 for a in site)
        s = tuple(a % 2 for a in site)
        ent.append((t, qv(s), P))
    # The odd cube adjacent to this edge. C[d] = g[d]; for the other axes C[a]
    # is rounded down to match the parity of g[d], so C has all coordinates of
    # equal parity (only odd cubes carry cube registers).
    C = [0, 0, 0]
    parity_d = g[d] % 2
    C[d] = g[d]
    for a in range(3):
        if a == d:
            continue
        C[a] = g[a] if g[a] % 2 == parity_d else g[a] - 1
    C = tuple(C)
    v = [0, 0, 0]
    for a in range(3):
        if a != d:
            assert g[a] - C[a] in (0, 1)
            v[a] = g[a] - C[a]
    idx = EDGES.index((d, tuple(v), tuple(1 if i == d else v[i] for i in range(3))))
    pstr = TABLE[idx]
    for k, ch in enumerate(pstr):
        if ch != "I":
            ent.append((cell_of(C), qcube(C, k), ch))
    return (sign, ent)


def to_template(entries, t0):
    out = []
    for cell, q, p in entries:
        off = tuple(c - a for c, a in zip(cell, t0))
        assert all(-1 <= o <= 1 for o in off), (entries, t0)
        out.append([off[0], off[1], off[2], q, p])
    return out


def loop_face(g, d1, d2):
    e1 = tuple(g[i] + (1 if i == d1 else 0) for i in range(3))
    e2 = tuple(g[i] + (1 if i == d2 else 0) for i in range(3))
    return mul_ops([edge_op_at(g, d1), edge_op_at(e1, d2), edge_op_at(e2, d1), edge_op_at(g, d2)])


def build():
    locs = [(a, b, c) for a in range(2) for b in range(2) for c in range(2)]
    vertex = [
        {"site": list(s), "sign": 1, "paulis": to_template(vertex_op_at(s)[1], (0, 0, 0))}
        for s in locs
    ]
    edge = []
    for s in locs:
        for d, dch in enumerate("xyz"):
            sign, ents = edge_op_at(s, d)
            edge.append({"site": list(s), "dir": dch, "sign": sign, "paulis": to_template(ents, (0, 0, 0))})
    stabilizers = []
    for fx in (0, 1):
        for gy in (0, 1):
            for gz in (0, 1):
                sign, st = loop_face((fx, gy, gz), 1, 2)
                stabilizers.append({"sign": sign, "paulis": to_template(state_to_entries(st), (0, 0, 0))})
    for fy in (0, 1):
        for gx in (0, 1):
            for gz in (0, 1):
                sign, st = loop_face((gx, fy, gz), 0, 2)
                stabilizers.append({"sign": sign, "paulis": to_template(state_to_entries(st), (0, 0, 0))})
    for fz in (0, 1):
        for gx in (0, 1):
            for gy in (0, 1):
                sign, st = loop_face((gx, gy, fz), 0, 1)
                stabilizers.append({"sign": sign, "paulis": to_template(state_to_entries(st), (0, 0, 0))})
    return {
        "lattice": "cubic",
        "cell": list(CELL),
        "qubits_per_cell": 16,
        "vertex": vertex,
        "edge": edge,
        "stabilizers": stabilizers,
    }


if __name__ == "__main__":
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "submission"
    d.mkdir(parents=True, exist_ok=True)
    enc = build()
    with open(d / "encoding.json", "w", encoding="utf-8") as f:
        json.dump(enc, f, separators=(",", ":"))
    print("wrote", d / "encoding.json", "vertex", len(enc["vertex"]), "edge", len(enc["edge"]), "stab", len(enc["stabilizers"]))
    ws = [len(e["paulis"]) for e in enc["edge"]]
    print("edge weights", sorted(ws), "max", max(ws))
