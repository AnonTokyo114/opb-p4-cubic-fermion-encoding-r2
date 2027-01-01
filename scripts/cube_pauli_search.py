#!/usr/bin/env python3
"""Search for a sparse stabilizer representation of the cube-edge commutation graph.

Each of the 12 edges of a unit cube gets a Pauli operator on a small cube register.
Two Paulis must anticommute iff the corresponding cube edges share a cube vertex.
The search is an exhaustive backtracking search over Paulis of weight <= 2.
"""
import itertools


def build_edges():
    edges = []
    for d in range(3):
        for v in itertools.product([0, 1], repeat=3):
            if v[d] == 0:
                w = list(v)
                w[d] = 1
                edges.append((d, v, tuple(w)))
    return edges


EDGES = build_edges()
N = len(EDGES)
# Two cube edges anticommute iff they share exactly one endpoint vertex.
ADJ = [[0] * N for _ in range(N)]
for i in range(N):
    si = set(EDGES[i][1:])
    for j in range(i + 1, N):
        if len(si & set(EDGES[j][1:])) == 1:
            ADJ[i][j] = ADJ[j][i] = 1


def paulis(m, maxwt=2):
    out = []
    for wt in range(1, maxwt + 1):
        for supp in itertools.combinations(range(m), wt):
            for ps in itertools.product("XZY", repeat=wt):
                x = z = 0
                for q, p in zip(supp, ps):
                    if p in "XY":
                        x |= 1 << q
                    if p in "ZY":
                        z |= 1 << q
                out.append((x, z))
    return out


def comm(a, b):
    return ((a[0] & b[1]).bit_count() + (a[1] & b[0]).bit_count()) & 1


def search(m, maxwt=2):
    P = paulis(m, maxwt)

    def ok(i, pi, assign):
        for j, pj in assign.items():
            if comm(P[pi], P[pj]) != ADJ[i][j]:
                return False
        return True

    def dfs(assign):
        if len(assign) == N:
            return dict(assign)
        best = None
        bestdom = None
        for i in range(N):
            if i in assign:
                continue
            dom = [pi for pi in range(len(P)) if all(comm(P[pi], P[assign[j]]) == ADJ[i][j] for j in assign)]
            if not dom:
                return None
            if bestdom is None or len(dom) < len(bestdom):
                best = i
                bestdom = dom
                if len(dom) == 1:
                    break
        for pi in bestdom:
            assign[best] = pi
            r = dfs(assign)
            if r is not None:
                return r
            del assign[best]
        return None

    # Fix edge 0 to X on qubit 0 to break the global Pauli symmetry.
    first = next(k for k, p in enumerate(P) if p == (1, 0))
    assign = {0: first}
    r = dfs(assign)
    if r is None:
        return None
    return {i: P[r[i]] for i in range(N)}


def fmt(v, m):
    x, z = v
    s = ""
    for q in range(m):
        xb = (x >> q) & 1
        zb = (z >> q) & 1
        if xb and zb:
            s += "Y"
        elif xb:
            s += "X"
        elif zb:
            s += "Z"
        else:
            s += "I"
    return s


if __name__ == "__main__":
    for m, maxwt in [(3, 2), (3, 1), (4, 2), (4, 1)]:
        print("searching m", m, "maxwt", maxwt, flush=True)
        r = search(m, maxwt)
        print("result", None if r is None else "found", flush=True)
        if r:
            for i, e in enumerate(EDGES):
                print(i, "axis", e[0], "verts", e[1], e[2], fmt(r[i], m))
            break
