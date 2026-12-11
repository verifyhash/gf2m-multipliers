# Smaller and shallower GF(2^m) and GF(2)[x] binary polynomial multipliers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25080639.svg)](https://doi.org/10.5281/zenodo.25080639)

Explicit, verified Boolean circuits for polynomial-basis multiplication in six binary fields
(`GF(2⁸)` AES through `GF(2¹²)` Classic McEliece, plus `GF(2¹²⁸)` AES-GCM GHASH) and unreduced
binary polynomial multiplication over `GF(2)[x]` (`Bin-poly-mult-16`, `Bin-poly-mult-18`, and
`Bin-poly-mult-128`).
Published by **VerifyHash** ([verifyhash.com](https://verifyhash.com)).

Each circuit has fewer gates, or the same number of gates at a lower depth, than the
best previously published circuits we found for that target and depth bound.

Gate model: two-input `AND` and `XOR` gates, each costing one gate; depth counts every
gate, and inputs have depth 0. All circuits have AND depth 1.
- Finite-field circuits: inputs `A0..A(m−1)`, `B0..B(m−1)`, outputs `C0..C(m−1)` (or `x0..x127`, `y0..y127`, `z0..z127` for `GF(2¹²⁸)` GHASH; bit `i` = coefficient of `xⁱ`).
- Unreduced polynomial multipliers: inputs `x0..x(n−1)`, `y0..y(n−1)`, outputs `z0..z(2n−2)` (bit `i` = coefficient of `xⁱ`).

<!-- VERIFYHASH-LATEST-RELEASES:START -->
## Latest Release Highlights (v1.4.0)

**Smaller and Shallower 128-Bit Binary Polynomial and GF(2^128) AES-GCM GHASH Multiplier Circuits (v1.4.0)** — full details & tables in [`RELEASE_v1.4.0.md`](RELEASE_v1.4.0.md).
- **Headline metrics:** GHASH-128: `11,666` gates (`3,744 AND`, `−144 AND` / `−50` total vs `v1.3.0`, `−306` vs `11,972 @ d20`, `+8` depth) @ `d28` & `11,755 @ d19` (`−217` gates & `−1` depth vs `11,972 @ d20`); `Bin-poly-mult-128`: `11,430 @ d17` (`−34` gates vs `11,464 @ d16`, `−11` depth vs `v1.3.0` `11,271 @ d28`).
- **Verify:** `python3 verify_128bit_v140.py` && `python3 verify_128bit_v130.py` && `sha256sum -c SHA256SUMS`
- **Release notes:** [`v1.4.0`](RELEASE_v1.4.0.md) · [`v1.3.0`](RELEASE_v1.3.0.md) · [`v1.2.0`](RELEASE_v1.2.0.md)
<!-- VERIFYHASH-LATEST-RELEASES:END -->

## 128-Bit AES-GCM GHASH & Binary Polynomial Multipliers *(v1.2.0–v1.4.0)*

### GF(2¹²⁸) AES-GCM GHASH (`x¹²⁸ + x⁷ + x² + x + 1`, `0x100000000000000000000000000000087`)

Plain polynomial basis (`x0` = constant term `1`, `x127` = `x¹²⁷`), matching `ghash_base.slp` in [Swapnil-jain/gf2m-circuits](https://github.com/Swapnil-jain/gf2m-circuits) (`11,972 = 3,888A + 8,084X @ d20`, contributed by `ahrazzle`). *(NIST SP 800-38D GCM reflected bit-ordering is a wire permutation of identical gate count and depth. In a different non-GHASH FFT-friendly basis, Bernstein & Chou ePrint 2014/729 achieve 9,062 bit operations; all circuits below are strictly in the standard GHASH polynomial basis.)*

| Release | Circuit | Gates | AND | XOR | Depth | Trade-off vs. External (`11,972 @ d20`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `v1.4.0` | [`gf2_128_ghash_11755_d19`](circuits/gf2_128_ghash_11755_d19.slp) | **11,755** | 3,888 | 7,867 | **19** | **−217 gates & −1 depth** (strictly dominates) |
| `v1.3.0` | [`gf2_128_ghash_11719_d20`](circuits/gf2_128_ghash_11719_d20.slp) | **11,719** | 3,888 | 7,831 | **20** | **−253 gates at identical depth 20** |
| `v1.3.0` | [`gf2_128_ghash_11718_d21`](circuits/gf2_128_ghash_11718_d21.slp) | **11,718** | 3,888 | 7,830 | **21** | **−254 gates** (`+1` depth) |
| `v1.3.0` | [`gf2_128_ghash_11716_d22`](circuits/gf2_128_ghash_11716_d22.slp) | **11,716** | 3,888 | 7,828 | **22** | **−256 gates** (`+2` depth) |
| `v1.4.0` | [`gf2_128_ghash_11666_d28`](circuits/gf2_128_ghash_11666_d28.slp) | **11,666** | **3,744** | 7,922 | **28** | **−306 gates & −144 AND** (`+8` depth) |

*(Earlier `v1.2.0` GHASH circuits `11,881 @ d20`, `11,874 @ d21`, and `11,869 @ d23` remain in `circuits/` for reproducibility and are superseded by `v1.3.0`–`v1.4.0`.)*

### `Bin-poly-mult-128` (128×128 → 255-bit unreduced product over `GF(2)[x]`)

| Release | Circuit | Gates | AND | XOR | Depth | Prior Published Baselines | Trade-off |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `v1.4.0` | [`bin_poly_mult_128_11430_d17`](circuits/bin_poly_mult_128_11430_d17.slp) | **11,430** | 3,888 | 7,542 | **17** | `11,464` (`3,888A+7,576X`) @ `d16` [J]; `11,486` [B09] | **−34 gates** vs. `11,464 @ d16` (`+1` depth); `−11` depth vs. `11,271 @ d28` |
| `v1.3.0` | [`bin_poly_mult_128_11271_d28`](circuits/bin_poly_mult_128_11271_d28.slp) | **11,271** | **2,808** | 8,463 | **28** | `11,464` @ `d16` [J]; `11,486` [B09] | **−193 gates & −1,080 AND** vs. `11,464` (`+12` depth); `−215` vs. `11,486` |

## Binary Extension Fields GF(2^m) (m = 8..12)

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

## Unreduced Binary Polynomial Multipliers GF(2)[x] (n = 16, 18) *(v1.1.0)*

| NIST Benchmark | Size | Circuit | Gates | AND | XOR | Depth | Official NIST Circuit Complexity [NIST-TC18] | Improvement |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `Bin-poly-mult-16` | 16×16 → 31 bits | [`bin_poly_mult_16_349_d7`](circuits/bin_poly_mult_16_349_d7.slp) | **349** | 144 | 205 | **7** | 349 (`144A + 205X`) @ depth 8 | **−1 depth** at identical 349 gates |
| `Bin-poly-mult-18` | 18×18 → 35 bits | [`bin_poly_mult_18_441_d8`](circuits/bin_poly_mult_18_441_d8.slp) | **441** | 162 | 279 | **8** | 454 (`195A + 259X`) @ depth 8 | **−13 total gates & −33 AND gates** at depth 8 |
| `Bin-poly-mult-18` | 18×18 → 35 bits | [`bin_poly_mult_18_454_d7`](circuits/bin_poly_mult_18_454_d7.slp) | **454** | 162 | 292 | **7** | 454 (`195A + 259X`) @ depth 8 | **−1 depth & −33 AND gates** at 454 gates |

## Prior work

- **[B09]** D. J. Bernstein, *Fast multiplication and its applications*, 2009 (`11,486` gates for `n = 128`).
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
  including `multipliers/circuits/M128.slp` at `11,464 @ d16`).
- **[A]** GF(2⁹), GF(2¹⁰), GF(2¹¹), and `ghash_base.slp` (`11,972 @ d20`) circuits contributed by
  [ahrazzle](https://github.com/ahrazzle) to `Swapnil-jain/gf2m-circuits` (`multipliers/contrib/`).

## Verify

Zero dependencies (Python 3 standard library):

```bash
python3 verify_gf256_circuits.py    # AES field: all 65,536 input pairs, plus must-fail controls
python3 verify_gf2m_circuits.py     # GF(2^9)..GF(2^12): exact symbolic (ANF) equivalence
python3 verify_polymult_circuits.py # Bin-poly-mult-{16,18}: exact ANF (all 2^32 / 2^36 inputs)
python3 verify_ghash128_circuits.py # v1.2.0 GHASH-128: exact GF(2)-bilinear proof (all 2^256 inputs)
python3 verify_128bit_v130.py       # v1.3.0 BPM-128 & GHASH-128: exact GF(2)-bilinear proof (all 2^256 inputs)
python3 verify_128bit_v140.py       # v1.4.0 GHASH-128 & BPM-128: exact GF(2)-bilinear proof (all 2^256 inputs)
sha256sum -c SHA256SUMS
```

## Release Lineage & Cite

All versions are permanently archived under Zenodo Concept DOI [10.5281/zenodo.25080639](https://doi.org/10.5281/zenodo.25080639):
- `v1.0.0` — `10.5281/zenodo.25080640` (`GF(2⁸)`–`GF(2¹²)`)
- `v1.1.0` — `10.5281/zenodo.25083639` (`GF(2⁸)` 108@d8, `GF(2¹⁰)` 165@d8, `Bin-poly-mult-{16,18}`)
- `v1.2.0` — `10.5281/zenodo.25084652` (initial `GF(2¹²⁸)` GHASH)
- `v1.3.0` — `10.5281/zenodo.25091362` (`Bin-poly-mult-128` 11,271@d28, `GF(2¹²⁸)` GHASH 11,719@d20..11,716@d22)
- `v1.4.0` — `10.5281/zenodo.25095075` (`GF(2¹²⁸)` GHASH 11,666/3,744A@d28 & 11,755@d19, `Bin-poly-mult-128` 11,430@d17)

## License

MIT, see [LICENSE](LICENSE). The earlier circuits are not included here. They belong to
[Swapnil-jain/gf2m-circuits](https://github.com/Swapnil-jain/gf2m-circuits) (Apache-2.0)
and [usnistgov/Circuits](https://github.com/usnistgov/Circuits).
