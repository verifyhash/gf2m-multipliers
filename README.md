# Smaller and shallower GF(2^m) multipliers for m = 8 (AES), 9, 10, 11 and 12

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25080639.svg)](https://doi.org/10.5281/zenodo.25080639)

Explicit, exhaustively verified Boolean circuits for polynomial-basis multiplication in
five binary fields, including the AES field GF(2⁸) and the Classic McEliece field GF(2¹²).
Published by **VerifyHash** ([verifyhash.com](https://verifyhash.com)).

Each circuit has fewer gates, or the same number of gates at a lower depth, than the
best published circuits we found for that field and depth bound.

Gate model: two-input `AND` and `XOR` gates, each costing one gate; inputs `A0..A(m−1)`,
`B0..B(m−1)`, outputs `C0..C(m−1)` (bit `i` = coefficient of `xⁱ`); depth counts every
gate, and inputs have depth 0. All circuits have AND depth 1.

## Results

| Field | Polynomial | Circuit | Gates | AND | XOR | Depth | Best published circuit we found | Gain |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| GF(2⁸) AES | x⁸+x⁴+x³+x+1 (`0x11B`) | [`gf256_aes_109_d7`](circuits/gf256_aes_109_d7.slp) | **109** | 36 | 73 | **7** | 110 @ depth 7 [J] | −1 gate at depth ≤ 7 and ≤ 8 |
| GF(2⁸) AES | | [`gf256_aes_107_d9`](circuits/gf256_aes_107_d9.slp) | **107** | 36 | 71 | **9** | 110 @ depth ≤ 11, 108 @ 12, 107 @ 13 [J] | −3 gates at depth ≤ 9…11; 107 gates 4 levels shallower |
| GF(2⁸) AES | | [`gf256_aes_112_d6`](circuits/gf256_aes_112_d6.slp) | 112 | 36 | 76 | 6 | 112 @ depth 6 [J]; 117 @ 6 [CMT] | equal at depth 6 (alternative circuit) |
| GF(2⁹) | x⁹+x⁴+1 (`0x211`) | [`gf512_940_140_d6`](circuits/gf512_940_140_d6.slp) | **140** | 57 | 83 | **6** | 144 @ depth 6 [A] | −4 gates at depth 6 |
| GF(2¹⁰) | x¹⁰+x³+1 (`0x409`) | [`gf1024_1030_165_d9`](circuits/gf1024_1030_165_d9.slp) | **165** | 63 | 102 | 9 | 172 @ depth 8 [A] | −7 gates |
| GF(2¹⁰) | | [`gf1024_1030_167_d8`](circuits/gf1024_1030_167_d8.slp) | **167** | 66 | 101 | **8** | 172 @ depth 8 [A] | −5 gates at the same depth |
| GF(2¹⁰) | | [`gf1024_1030_169_d7`](circuits/gf1024_1030_169_d7.slp) | **169** | 66 | 103 | **7** | 172 @ depth 8 [A] | −3 gates and 1 level shallower |
| GF(2¹¹) | x¹¹+x²+1 (`0x805`) | [`gf2048_1120_197_d9`](circuits/gf2048_1120_197_d9.slp) | **197** | 74 | 123 | 9 | 199 @ depth 8 [A] | −2 gates |
| GF(2¹¹) | | [`gf2048_1120_198_d8`](circuits/gf2048_1120_198_d8.slp) | **198** | 74 | 124 | **8** | 199 @ depth 8 [A] | −1 gate at the same depth |
| GF(2¹²) McEliece | x¹²+x³+1 (`0x1009`) | [`gf4096_1230_207_d7`](circuits/gf4096_1230_207_d7.slp) | **207** | 81 | 126 | **7** | 210 @ depth 17 [J] | −3 gates and 10 levels shallower |

Previous circuits that remain best where ours are not: GF(2⁸), 107 gates is also the smallest
earlier size (at depth 13 [J]); GF(2⁹), 136 gates at depth 7 [A] is smaller than our
depth-6 circuit. None of the circuits is proved optimal.

## Prior work

- **[CMT]** NIST Circuit Minimization Team (Boyar, Peralta et al.), 2010:
  `gf256-84310-mult.slp`, 117 gates at depth 6, in
  [usnistgov/Circuits](https://github.com/usnistgov/Circuits).
- **[J]** S. Jain, *Smaller Gate Counts for Polynomial-Basis Binary-Field Multipliers*,
  preprint, October 2026 ([paper](https://www.researchgate.net/publication/415561348),
  circuits in [Swapnil-jain/gf2m-circuits](https://github.com/Swapnil-jain/gf2m-circuits),
  compared at commit `9daf883`).
- **[A]** GF(2⁹), GF(2¹⁰) and GF(2¹¹) circuits contributed by
  [ahrazzle](https://github.com/ahrazzle) to the same repository (`multipliers/contrib/`).

The AES circuits were synthesized from scratch over the textbook 36-product 4+4 Karatsuba
decomposition (10 + 10 XOR gates for the input forms, 36 AND gates). They are not derived
from Jain's circuits, although his 36-AND circuits use the same standard product set. The
gains come from the XOR layer that maps the products to the outputs. For GF(2¹⁰), GF(2¹¹)
and GF(2¹²) our circuits use different product counts from the earlier circuits and beat
the earlier smallest totals outright.

## Verify

Zero dependencies (Python 3 standard library):

```bash
python3 verify_gf256_circuits.py   # AES field: all 65,536 input pairs, plus must-fail controls
python3 verify_gf2m_circuits.py    # GF(2^9)..GF(2^12): exact symbolic (ANF) equivalence,
                                   # 20,000 random concrete checks each, plus must-fail controls
sha256sum -c SHA256SUMS
```

Both verifiers check that each file is a valid straight-line program (every gate refers
only to inputs and earlier gates) and recompute the gate, AND, XOR and depth counts. Their
must-fail controls are a wrong reduction polynomial and the circuit with its last gate
inverted. Both must be rejected.

Side-by-side comparison with the earlier circuits, with the same parser and the same depth rule:

```bash
git clone https://github.com/Swapnil-jain/gf2m-circuits
python3 compare.py gf2m-circuits
```

`compare.py` evaluates every circuit of both sets on all 2^(2m) input pairs (2¹⁶ to 2²⁴)
and prints the counts and the fewest gates per depth bound for each field.

## File format

One gate per line, `name = x ^ y` (XOR) or `name = x & y` (AND), in evaluation order;
`C0 = name` … name the outputs; `#` starts a comment.

## How this was made

The circuits were found by AI-driven computer search set up and directed by VerifyHash. Repository text and scripts were also written with AI assistance (Claude). Every result was checked independently, and the verifiers here let anyone re-check it.

## Cite

VerifyHash, *Smaller and shallower GF(2^m) multipliers for m = 8 (AES), 9, 10, 11 and 12*, 2026.
https://github.com/verifyhash/gf2m-multipliers, doi:[10.5281/zenodo.25080639](https://doi.org/10.5281/zenodo.25080639) (concept DOI, always the latest version).

## License

MIT, see [LICENSE](LICENSE). The earlier circuits are not included here. They belong to
[Swapnil-jain/gf2m-circuits](https://github.com/Swapnil-jain/gf2m-circuits) (Apache-2.0)
and [usnistgov/Circuits](https://github.com/usnistgov/Circuits).
