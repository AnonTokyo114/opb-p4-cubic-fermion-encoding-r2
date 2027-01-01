# Work log — Problem 4 (fermion-encoding-lattice-v2)

Date: 2026-12-31. Agent: DeepSeek Harness coding agent (deepseek-flash).

Public repository layout: `scripts/` holds portable copies of the construction
and search scripts (paths resolved relative to the repo root); `submission/encoding.json`,
`check_output.txt`, `log.md` and `README.md` are the submitted materials. Paths named
`labs/...` below refer to the original workspace layout. Task-package files (`check.py`)
are not redistributed; place them in `task_package/` or set `TASK_DIR`.

## 1. Task and rules

- Downloaded only the public task package files (`task.md`, `tests/check.py`) from the
  gated Hugging Face dataset `OpenPhysics-Bench/openphysics-bench/tasks/fermion-encoding-lattice-v2`.
- No `solution/` or `private/` files were accessed.
- Rule check: reading papers and searching the literature is allowed; downloading encoding
  data files or code written by authors of the record constructions is forbidden; notes
  must be kept. Construction data here are generated locally.
- The literature cutoff is 2026-11-26. A web search for background returned community
  issue titles/snippets; no encoding data, code, or other source from after the cutoff is
  redistributed or used as a computational input in this package.
- The task statement quotes a published compact cubic encoding with r = 5/2, w = 4
  (one vertex qubit per site, plus one qubit on each face of every fourth cube).

## 2. Baseline: r = 5/2, w = 4 (L2)

First built the compact cubic encoding from the task statement with a 2 x 2 x 2 cell:
8 site qubits plus 12 face qubits (6 face qubits on each of the two odd cubes per cell),
Q = 20, r = 5/2, w = 4. The official checker reported valid = true, milestone L2,
score 30.0. This confirmed the checker setup and the lattice/orientation conventions.
The baseline builder is not needed to reproduce the final r = 2 submission and is not
included in `scripts/`.

## 3. Reducing to 16 qubits per cell

Observation: in the compact construction every edge meets exactly one odd cube, and the
face qubits attached to that cube encode the 12 cube-edge commutation relations. If the
six face qubits of an odd cube are replaced by a 4-qubit "cube register", each edge can
carry a sparse 4-qubit Pauli acting on its adjacent odd cube's register. Per 2 x 2 x 2
cell this replaces 12 face qubits by two 4-qubit registers (8 qubits), so Q = 8 + 8 = 16
and r = 2 while the site qubits and edge operators stay unchanged.

The required cube-register condition: assign a Pauli to each of the 12 edges of a unit
cube such that two cube-edge Paulis anticommute iff the corresponding cube edges share
a cube vertex, and commute otherwise. The cube-edge adjacency matrix has GF(2)
symplectic rank 6. `labs/cube_pauli_search.py` exhaustively searched Paulis of weight at
most 2 on m = 3 and m = 4 register qubits:

- m = 3, maxwt 2: no solution;
- m = 3, maxwt 1: no solution;
- m = 4, maxwt 2: first solution found. For example, the first table returned by that
  search was
  `['XIII','IIYI','IYII','IIIX','ZXII','IIZZ','YZII','IIXY','YIXI','IZIY','ZIZI','IXIZ']`.
  It satisfies the commutation graph, but when assembled into the full encoding the
  official checker rejected it with
  `the stabilizer group contains -I (inconsistent stabilizer signs)`
  (local diagnosis: some face loops, including the (0,0,0) xz and xy faces, reduce to
  -I; the weight-1 entries collapse the loop Pauli part).
- The table order is determined by the 12 cube edges: for each axis d = x, y, z, the
  four edges are ordered by the two free corner bits (00, 01, 10, 11).

## 4. Finding a plaquette-consistent table

Because a commutation-valid table need not give consistent plaquette signs, the
backtracking search was randomized (`labs/random_cube_search.py`): random variable order
and random candidate order, then every candidate table was assembled into a full
encoding and tested with the unmodified official checker. Seeds 0, 7 and 13 produced
fully valid encodings; the first valid table (seed 0) was selected and embedded in
`make_fermion_r2.py`:

```
['ZIIY','IYYI','YIIX','IXZI',
 'YIIY','IXYI','ZIIX','IYZI',
 'IIZX','ZYII','YXII','IIYY']
```

For this table the official checker reports no `-I`, all pair/plaquette relations pass,
and the counting dimension is exact on every patch. The selected table is the one
in the submission; the randomized search is reproducible via
`python scripts/random_cube_search.py 0 1`.

## 5. Final package and check

- Cell 2 x 2 x 2 (8 modes), Q = 16 qubits, ratio r = 16/8 = 2.
- 8 vertex templates (Z on the 8 site qubits), 24 edge templates (all weight 4),
  24 stabilizer templates (the 24 plaquette loops per cell).
- Weight maxima: edges 4, vertices 1, hopping terms 4, density-density terms 2.
- Canonical submission: `submission/encoding.json` (6,203 bytes, SHA-256
  `3b5984ae1af9395956eff3626121f643bd7994554cd76d57a7b78574dd70358e`).
- Re-ran `make_fermion_r2.py` from scratch and then the unmodified `check.py`.
  Final verdict:

```json
{"valid": true, "level": "A", "milestone": "L3", "score": 65.0, "weight": 4, "ratio": "2", "square": null, "records_version": "5a1640bd845e", "message": "valid encoding. cubic: cell 2x2x2 (8 modes, 16 qubits), ratio 2 = 2.0000 qubits/mode, max weight 4 (edges 4, vertices 1, hopping terms 4, density-density terms 2), 24 stabilizer templates; Z^3: 1252 pair relations + 24 plaquettes ok (box of 5184 stabilizer translates, rank 2070, no -I); tori: 6x6x6: n=432 N=216 rank=217 k=215 parity fixed; 8x8x8: n=1024 N=512 rank=513 k=511 parity fixed; counting exact on every periodic patch (Fitting-ideal certificate, residual 9x9); score 65.0 (L3); square calibration: none; using built-in records (records file not present); records version 5a1640bd845e; total 0.3s"}
```

The local Windows checker used the built-in records fallback (`records_version
5a1640bd845e`). The checker reports raw score 65.0 at L3; the task's published grading
caps L3 at 50 / 100. The L4 target is not reached.

## 6. Duplicate / novelty check

`labs/commons_contributions.json` (accepted-results data checked 2026-12-31) lists for
Problem 4:

- #267 (Denis Titov, accepted 2026-12-06, grade B): weight-3 Pauli encodings impossible;
  translation pairing bound `Q >= M + d - 1`; cubic example M = 2, Q = 4, w = 4.
- #5169 (Denis Titov, accepted 2026-12-23, grade B): sharp density bound for a class of
  weight-4 cubic encodings; the result states that its JSON verifies a ratio-two example
  and that no score or construction priority is claimed.
- #15480 (Farzad Jafarihonar, accepted 2026-12-30, grade B): `Q >= 2M - T/2` for
  periodic endpoint-only encodings with one-qubit parities, plus the possible X/Y splits
  for T = 0.

A ratio-two example is therefore already known, and this work is an independent
construction and benchmark run record at the L3 milestone, not a new lower bound, not an
L4 solution, and not a priority claim. `join.txt` says a result that repeats an accepted
one cannot be listed again; the submission is framed as an independent benchmark run
record.

## 7. Commands used

```text
python scripts/make_fermion_r2.py
python scripts/run_check_fermion.py
```

(For the runner, `TASK_DIR` points to the folder containing the task `check.py`.)

Sources: task package `fermion-encoding-lattice-v2` on Hugging Face (`task.md`,
`tests/check.py`); `join.txt`; `commons_contributions.json`.
