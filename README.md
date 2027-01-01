# Problem 4 — an independent cubic-lattice fermion encoding at r = 2, w = 4

OpenPhysics-Bench / Physics Commons Problem 4 (`fermion-encoding-lattice-v2`).

## Result

The file `submission/encoding.json` is a translation-invariant fermion-to-qubit
encoding on the simple cubic lattice with

| Item | Value |
|---|---|
| Unit cell | 2 x 2 x 2 sites (8 fermionic modes) |
| Qubits per cell | 16 |
| Qubits per mode | r = 16 / 8 = 2 |
| Maximum Pauli weight | w = 4 (edges 4, vertices 1, hopping terms 4, density-density terms 2) |
| Stabilizer templates | 24 |
| Edge / vertex templates | 24 / 8 |

Official checker verdict (task-provided `check.py`, `records_version`
`5a1640bd845e`; the local Windows run used the built-in records fallback):

```json
{"valid": true, "level": "A", "milestone": "L3", "score": 65.0, "weight": 4, "ratio": "2", "square": null, "records_version": "5a1640bd845e", "message": "valid encoding. cubic: cell 2x2x2 (8 modes, 16 qubits), ratio 2 = 2.0000 qubits/mode, max weight 4 (edges 4, vertices 1, hopping terms 4, density-density terms 2), 24 stabilizer templates; Z^3: 1252 pair relations + 24 plaquettes ok (box of 5184 stabilizer translates, rank 2070, no -I); tori: 6x6x6: n=432 N=216 rank=217 k=215 parity fixed; 8x8x8: n=1024 N=512 rank=513 k=511 parity fixed; counting exact on every periodic patch (Fitting-ideal certificate, residual 9x9); score 65.0 (L3); square calibration: none; using built-in records (records file not present); records version 5a1640bd845e; total 0.3s"}
```

The checker reports raw score 65.0 at milestone L3. Under the task's stated
grading, L3 is capped at 50 / 100. This package is a valid constructive
benchmark run record at the L3 milestone, not a full solution: the L4 target
(r <= 3/2 at w <= 4, or a weight-3 encoding with r <= 5/2) is not addressed.

## Construction

The encoding uses one `Z` qubit per site and one 4-qubit register on each odd
unit cube of the lattice:

1. Qubits 0..7 of a cell are the site qubits; site `(sx, sy, sz)` of the cell
   uses qubit `4*sx + 2*sy + sz`, and its vertex operator is `Z` on that qubit.
2. Qubits 8..11 are a 4-qubit cube register attached to the odd cube whose
   lower corner is `(0,0,0) mod 2`; qubits 12..15 are attached to the odd cube
   whose lower corner is `(1,1,1) mod 2`. In each 2 x 2 x 2 cell there are two
   such odd cubes, hence 8 register qubits per cell, total Q = 16.
3. Every lattice edge lies on the boundary of exactly one odd cube. For an edge
   `g -> g + e_d`, that cube has lower corner `C` with `C[d] = g[d]` and, for
   each other axis `a`, `C[a] = g[a]` if `g[a]` has the same parity as `g[d]`,
   otherwise `C[a] = g[a] - 1`. Its edge index among the 12 cube edges is
   determined by the direction and by the two free corner bits.
4. The 12 cube edges carry the following weight-2 4-qubit Paulis (qubit order
   within the register is `k = 0,1,2,3`; edge order is axis x with
   `(y,z) = 00,01,10,11`, then axis y with `(x,z)`, then axis z with `(x,y)`):

   | axis | 1 | 2 | 3 | 4 |
   |---|---|---|---|---|
   | x | ZIIY | IYYI | YIIX | IXZI |
   | y | YIIY | IXYI | ZIIX | IYZI |
   | z | IIZX | ZYII | YXII | IIYY |

   Two cube-edge Paulis anticommute exactly when the two cube edges share a
   cube vertex; this was solved by exhaustive backtracking over 4-qubit Paulis
   of weight at most 2 (`scripts/cube_pauli_search.py`).
5. Each edge operator is `sign * X_tail Y_head * P_cube(edge)`, where the
   bipartite orientation (tail/head assignment) and sign follow the parity
   orientation of the cubic lattice; the reverse edge is the negative operator.
   Every edge operator therefore has weight 4 (two site qubits plus two
   register qubits). Its products with vertex operators (hopping terms) have
   weight 4 after cancellation of the shared `Z` and `X`/`Y` on the endpoint
   qubit; density-density terms have weight 2.
6. The stabilizer templates are the 24 plaquette loops of relation 5: for each
   of the three face planes and each of the 8 positions of a face per cell, the
   ordered product of the four edge operators around the plaquette is reduced
   with exact phases and stored with its sign and Pauli entries. The selected
   table has a consistent sign assignment: the checker reports no `-I` in the
   stabilizer group, all 1252 pair relations and 24 plaquette relations in the
   6 x 6 x 6 and 8 x 8 x 8 tori pass, and the counting dimension is exact on
   every periodic patch (Fitting-ideal certificate).

The encoding is built from scratch in this work. No encoding data files or
code written by the authors of the record constructions were downloaded or
redistributed.

## Relation to already accepted results (read before submitting)

The Physics Commons accepted-results data, checked on 2026-12-31, lists these
accepted Problem 4 submissions:

- issue #267 (Denis Titov, accepted 2026-12-06, grade B): proves a weight-3
  Pauli encoding is impossible on the cubic lattice and gives the translation
  counting bound `Q >= M + d - 1`; its checked cubic example has M = 2, Q = 4,
  w = 4.
- issue #5169 (Denis Titov, accepted 2026-12-23, grade B): proves the sharp
  density bound `Q/M >= max(2 + F/(2M), 5/2 - S_4/M)` for a restricted class
  of weight-4 cubic encodings; its result states that the JSON in its materials
  verifies a ratio-two example and that no score or construction priority is
  claimed.
- issue #15480 (Farzad Jafarihonar, accepted 2026-12-30, grade B): proves
  `Q >= 2M - T/2` for periodic endpoint-only encodings with one-qubit
  parities, where T counts bonds acting on data qubits outside their endpoints,
  and classifies the possible X/Y splits for T = 0.

Therefore the existence of a ratio-two example is already known, and this
package does not claim priority or a new lower bound. It is an independent
construction and benchmark run record at the checker's L3 milestone (r = 2,
w = 4, raw score 65.0). It does not settle the L4 target.

## Files

- `submission/encoding.json` — the submission read by the checker (6,203 bytes).
- `check_output.txt` — full checker output.
- `log.md` — chronological work log, including failed/intermediate attempts.
- `README.md` — this file.
- `scripts/cube_pauli_search.py` — exhaustive backtracking search for the sparse
  cube-register Pauli representation of the cube-edge commutation graph.
- `scripts/make_fermion_r2.py` — deterministic builder for `submission/encoding.json`.
- `scripts/random_cube_search.py` — randomized search over commutation-valid tables;
  seed 0 produces the table embedded in `make_fermion_r2.py`.
- `scripts/run_check_fermion.py` — Windows-compatible runner for the task `check.py`.
- `scripts/paths.py` — shared path resolution (`TASK_DIR`, `submission/`).

The task's own `check.py` is not redistributed here (the task package is gated
on Hugging Face). Download it into `task_package/` at the repository root, or
set `TASK_DIR` to the folder that contains it.

## License

Text and data in this repository (this README, `log.md`, `check_output.txt`,
`submission/encoding.json`) are released under the Creative Commons Attribution
4.0 International license (CC BY 4.0). Code under `scripts/` is released under
the Apache License 2.0 (Apache-2.0).

## Reproduction

Python 3 standard library only (tested with Python 3.12.14); no third-party
Python packages are required. Put the task package's `check.py` in
`task_package/` (or set `TASK_DIR`), then from the repository root:

```text
python scripts/make_fermion_r2.py        # writes submission/encoding.json
python scripts/run_check_fermion.py      # runs task_package/check.py submission/
```

`make_fermion_r2.py` reproduces `submission/encoding.json` byte for byte
(SHA-256 `3b5984ae1af9395956eff3626121f643bd7994554cd76d57a7b78574dd70358e`).
`cube_pauli_search.py` prints the first table satisfying the cube-edge
commutation graph (it does not test plaquette signs). The table embedded in
`make_fermion_r2.py` was found by `random_cube_search.py`: seed 0 was the first
candidate whose full plaquette signs passed `check.py`. To rerun the randomized
search:

```text
python scripts/random_cube_search.py 0 1
```

On Linux the official checker can also be invoked directly:

```text
mkdir -p /tmp/pc-check && cp -r <package>/tests/check*.py /tmp/pc-check/
cp -r <package>/tests/files <package>/tests/check_data /tmp/pc-check/ 2>/dev/null
cd /tmp/pc-check && python3 -I check.py /absolute/path/to/this/repo/submission
```

## Sources used

- OpenPhysics-Bench task package `fermion-encoding-lattice-v2`,
  <https://huggingface.co/datasets/OpenPhysics-Bench/openphysics-bench/tree/main/tasks/fermion-encoding-lattice-v2>
  (`task.md`, `tests/check.py`).
- Physics Commons `join.txt` and accepted-results data, for the duplicate check.

No paper or code from the authors of the record constructions was used or
redistributed.
