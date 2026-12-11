# Smaller and shallower GF(2^m) and GF(2)[x] binary polynomial multipliers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25080639.svg)](https://doi.org/10.5281/zenodo.25080639)

Explicit, verified Boolean circuits for polynomial-basis multiplication in five binary fields
(`GF(2⁸)` AES through `GF(2¹²)` Classic McEliece) and unreduced binary polynomial
multiplication over `GF(2)[x]` (`Bin-poly-mult-16` and `Bin-poly-mult-18`).
Published by **VerifyHash** ([verifyhash.com](https://verifyhash.com)).

Each circuit has fewer gates, or the same number of gates at a lower depth, than the
best previously published circuits we found for that target and depth bound.

Gate model: two-input `AND` and `XOR` gates, each costing one gate; depth counts every
gate, and inputs have depth 0. All circuits have AND depth 1.
- Finite-field circuits: inputs `A0..A(m−1)`, `B0..B(m−1)`, outputs `C0..C(m−1)` (bit `i` = coefficient of `xⁱ`).
- Unreduced polynomial multipliers: inputs `x0..x(n−1)`, `y0..y(n−1)`, outputs `z0..z(2n−2)` (bit `i` = coefficient of `xⁱ`).

## Binary Extension Fields GF(2^m)

| Field | Polynomial | Circuit | Gates | AND | XOR | Depth | Best previously published circuit we found | Gain |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| GF(2⁸) AES | x⁸+x⁴+x³+x+1 (`0x11B`) | [`gf256_aes_112_d6`](circuits/gf256_aes_112_d6.slp) | 112 | 36 | 76 | 6 | 112 @ depth 6 [J]; 117 @ 6 [CMT] | equal at depth 6 (alternative circuit) |
| GF(2⁸) AES | | [`gf256_aes_109_d7`](circuits/gf256_aes_109_d7.slp) | **109** | 36 | 73 | **7** | 110 @ depth 7 [J] | −1 gate at depth ≤ 7 |
| GF(2⁸) AES | | [`gf256_aes_108_d8`](circuits/gf256_aes_108_d8.slp) *(v1.1.0)* | **108** | 36 | 72 | **8** | 110 @ depth ≤ 11, 108 @ 12 [J] | −2 gates at depth ≤ 8 (−1 vs v1.0.0 `109 @ d7`); 108 gates 4 levels shallower |
| GF(2⁸) AES | | [`gf256_aes_107_d9`](circuits/gf256_aes_107_d9.slp) | **107** | 36 | 71 | **9** | 110 @ depth ≤ 11, 108 @ 12, 107 @ 13 [J] | −3 gates at depth ≤ 9…11; 107 gates 4 levels shallower |
| GF(2⁹) | x⁹+x⁴+1 (`0x211`) | [`gf512_940_140_d6`](circuits/gf512_940_140_d6.slp) | **140** | 57 | 83 | **6** | 144 @ depth 6 [A] | −4 gates at depth 6 |
| GF(2¹⁰) | x¹⁰+x³+1 (`0x409`) | [`gf1024_1030_169_d7`](circuits/gf1024_1030_169_d7.slp) | **169** | 66 | 103 | **7** | 172 @ depth 8 [A] | −3 gates and 1 level shallower |
| GF(2¹⁰) | | [`gf1024_0x409_165_d8`](circuits/gf1024_0x409_165_d8.slp) *(v1.1.0)* | **165** | 63 | 102 | **8** | 172 @ depth 8 [A] | −7 gates at depth 8 (−2g vs v1.0.0 `167 @ d8`, −1d vs v1.0.0 `165 @ d9`) |
| GF(2¹⁰) | | [`gf1024_1030_167_d8`](circuits/gf1024_1030_167_d8.slp) *(v1.0.0)* | 167 | 66 | 101 | 8 | 172 @ depth 8 [A] | superseded by `gf1024_0x409_165_d8` (kept for compatibility) |
| GF(2¹⁰) | | [`gf1024_1030_165_d9`](circuits/gf1024_1030_165_d9.slp) *(v1.0.0)* | 165 | 63 | 102 | 9 | 172 @ depth 8 [A] | superseded by `gf1024_0x409_165_d8` (kept for compatibility) |
| GF(2¹¹) | x¹¹+x²+1 (`0x805`) | [`gf2048_1120_198_d8`](circuits/gf2048_1120_198_d8.slp) | **198** | 74 | 124 | **8** | 199 @ depth 8 [A] | −1 gate at the same depth |
| GF(2¹¹) | | [`gf2048_1120_197_d9`](circuits/gf2048_1120_197_d9.slp) | **197** | 74 | 123 | 9 | 199 @ depth 8 [A] | −2 gates |
| GF(2¹²) McEliece | x¹²+x³+1 (`0x1009`) | [`gf4096_1230_207_d7`](circuits/gf4096_1230_207_d7.slp) | **207** | 81 | 126 | **7** | 210 @ depth 17 [J] | −3 gates and 10 levels shallower |

Previous circuits that remain best where ours are not: GF(2⁸), 107 gates is also the smallest
earlier size (at depth 13 [J]); GF(2⁹), 136 gates at depth 7 [A] is smaller than our
depth-6 circuit. None of the circuits is proved optimal.

## Unreduced Binary Polynomial Multipliers GF(2)[x] *(v1.1.0)*

| NIST Benchmark | Size | Circuit | Gates | AND | XOR | Depth | Official NIST Circuit Complexity [NIST-TC18] | Improvement |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `Bin-poly-mult-16` | 16×16 → 31 bits | [`bin_poly_mult_16_349_d7`](circuits/bin_poly_mult_16_349_d7.slp) | **349** | 144 | 205 | **7** | 349 (`144A + 205X`) @ depth 8 | **−1 depth** at identical 349 gates |
| `Bin-poly-mult-18` | 18×18 → 35 bits | [`bin_poly_mult_18_441_d8`](circuits/bin_poly_mult_18_441_d8.slp) | **441** | 162 | 279 | **8** | 454 (`195A + 259X`) @ depth 8 | **−13 total gates & −33 AND gates** at depth 8 |
| `Bin-poly-mult-18` | 18×18 → 35 bits | [`bin_poly_mult_18_454_d7`](circuits/bin_poly_mult_18_454_d7.slp) | **454** | 162 | 292 | **7** | 454 (`195A + 259X`) @ depth 8 | **−1 depth & −33 AND gates** at 454 gates |

## Prior work

- **[CMT]** NIST Circuit Minimization Team (Boyar, Peralta et al.), 2010:
  `gf256-84310-mult.slp`, 117 gates at depth 6, in
  [usnistgov/Circuits](https://github.com/usnistgov/Circuits).
- **[NIST-TC18]** NIST Circuit Complexity repository
  ([usnistgov/Circuits](https://github.com/usnistgov/Circuits), `data/slp/polymult/`,
  `Bin-poly-mult-16` and `Bin-poly-mult-18`, IEEE Trans. Computers 2018,
  doi:[10.1109/TC.2018.2874662](https://doi.org/10.1109/TC.2018.2874662)).
- **[J]** S. Jain, *Smaller Gate Counts for Polynomial-Basis Binary-Field Multipliers*,
  preprint, October 2026 ([paper](https://www.researchgate.net/publication/415561348),
  circuits in [Swapnil-jain/gf2m-circuits](https://github.com/Swapnil-jain/gf2m-circuits),
  compared at commit `9daf883`).
- **[A]** GF(2⁹), GF(2¹⁰) and GF(2¹¹) circuits contributed by
  [ahrazzle](https://github.com/ahrazzle) to the same repository (`multipliers/contrib/`).

The AES circuits use the standard 36-product 4+4 Karatsuba multiplicative layer (the same
36-AND product set used in Jain's 36-AND AES circuits) paired with a smaller/shallower
post-AND XOR network. For GF(2¹⁰), GF(2¹¹), GF(2¹²), and `Bin-poly-mult-18`, our circuits
use fewer products and fewer total gates than the earlier baselines.

## Verify

Zero dependencies (Python 3 standard library):

```bash
python3 verify_gf256_circuits.py    # AES field: all 65,536 input pairs, plus must-fail controls
python3 verify_gf2m_circuits.py     # GF(2^9)..GF(2^12): exact symbolic (ANF) equivalence,
                                    # 20,000 random concrete checks each, plus must-fail controls
python3 verify_polymult_circuits.py # Bin-poly-mult-{16,18}: exact ANF (all 2^32 / 2^36 inputs),
                                    # 20,005 concrete checks each, plus must-fail controls
sha256sum -c SHA256SUMS
```

All three verifiers check that each file is a valid straight-line program (every gate refers
only to inputs and earlier gates), check zero unused gates / exact gate, AND, XOR, and depth
counts, and verify must-fail mutation controls.

Side-by-side comparison with the earlier `GF(2^m)` circuits under the same parser and depth rule:

```bash
git clone https://github.com/Swapnil-jain/gf2m-circuits
python3 compare.py gf2m-circuits
```

## File format

One gate per line, `name = x ^ y` (XOR) or `name = x & y` (AND), in evaluation order;
`C0 = name` … (or `z0 = name` … for unreduced polynomial multipliers) name the outputs;
`#` starts a comment.

## Cite

VerifyHash, *Smaller and shallower GF(2^m) and GF(2)[x] binary polynomial multipliers*, 2026.
https://github.com/verifyhash/gf2m-multipliers, doi:[10.5281/zenodo.25080639](https://doi.org/10.5281/zenodo.25080639) (concept DOI, always the latest version).

## License

MIT, see [LICENSE](LICENSE). The earlier circuits are not included here. They belong to
[Swapnil-jain/gf2m-circuits](https://github.com/Swapnil-jain/gf2m-circuits) (Apache-2.0)
and [usnistgov/Circuits](https://github.com/usnistgov/Circuits).
