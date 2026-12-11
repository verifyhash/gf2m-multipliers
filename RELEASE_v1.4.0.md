# `verifyhash/gf2m-multipliers` — v1.4.0 Additions (128-Bit GHASH & Bin-poly-mult-128 Pareto Frontier)

**Published by [VerifyHash](https://verifyhash.com)**

Three new exact-verified two-input Boolean straight-line programs (`AND` + `XOR`, **AND-depth 1**) extending the 128-bit Pareto frontier of `verifyhash/gf2m-multipliers` (Zenodo Concept DOI `10.5281/zenodo.25080639`; versions `v1.0.0` `10.5281/zenodo.25080640`, `v1.1.0` `10.5281/zenodo.25083639`, `v1.2.0` `10.5281/zenodo.25084652`, `v1.3.0` `10.5281/zenodo.25091362`):

- **New smallest polynomial-basis GF(2^128) AES-GCM GHASH circuit (`11,666` gates, `3,744 AND + 7,922 XOR`, depth `28`):** breaks the `3,888`-AND Karatsuba barrier by `−144 AND` gates and reduces total gates by `−50` vs. our `v1.3.0` `11,716 @ d22` (`−306` gates vs. the `11,972 @ d20` external baseline, trading `+8` depth).
- **New depth-19 GF(2^128) AES-GCM GHASH circuit (`11,755` gates, `3,888 AND + 7,867 XOR`, depth `19`):** strictly dominates the external `11,972 @ d20` baseline on **both** gates (`−217`) and depth (`−1`), and adds a shallower Pareto point (`−1` depth, `+36` gates) relative to our `v1.3.0` `11,719 @ d20`.
- **New shallow `Bin-poly-mult-128` circuit (`11,430` gates, `3,888 AND + 7,542 XOR`, depth `17`):** achieves `−34` gates vs. Jain's `M128.slp` (`11,464 @ d16`, trading `+1` depth) while cutting `−11` levels of depth relative to our `v1.3.0` `11,271 @ d28` (`+159` gates).

## Summary of New v1.4.0 Circuits

### 1. GF(2^128) AES-GCM GHASH (`x^128 + x^7 + x^2 + x + 1`, `0x100000000000000000000000000000087`)

Plain polynomial basis (`x0` = constant term `1`, `x127` = `x^127`), matching `multipliers/contrib/circuits/ghash_base.slp` in `Swapnil-jain/gf2m-circuits` (`ahrazzle` / Aska Digital, Oct 2026). *(NIST SP 800-38D GCM reflected bit-ordering is an input/output wire permutation of identical gate count and depth.)*

| Circuit File | Gates (`AND + XOR`) | Depth | AND-Depth | Prior External Baseline (`ghash_base.slp`, Oct 2026) | Trade-off vs. External (`11,972 @ d20`) | Trade-off vs. VerifyHash `v1.3.0` |
| :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| `circuits/gf2_128_ghash_11755_d19.slp` | **11,755** (`3,888A + 7,867X`) | **19** | 1 | `11,972` (`3,888A + 8,084X`) @ `d=20` | **−217 gates and −1 depth** (strictly dominates) | `−1` depth, `+36` gates vs. `11,719 @ d20` |
| `circuits/gf2_128_ghash_11666_d28.slp` | **11,666** (`3,744A + 7,922X`) | **28** | 1 | `11,972` (`3,888A + 8,084X`) @ `d=20` | **−306 gates & −144 AND** (trades `+8` depth) | **−50 gates & −144 AND** (trades `+6` depth vs. `11,716 @ d22`) |

Combined GF(2^128) GHASH Pareto curve in this repository (`v1.3.0` + `v1.4.0`): `11,755 @ d19` · `11,719 @ d20` · `11,718 @ d21` · `11,716 @ d22` · `11,666 @ d28` (3,744 AND).

*Basis context:* In a different non-GHASH FFT-friendly basis of GF(2^128), Bernstein & Chou (ePrint 2014/729) achieve 9,062 bit operations; all GHASH circuits here are strictly in the standard AES-GCM polynomial basis modulo `x^128 + x^7 + x^2 + x + 1`.

### 2. `Bin-poly-mult-128` (128 × 128 → 255-bit unreduced product over GF(2)[x])

| Circuit File | Gates (`AND + XOR`) | Depth | AND-Depth | Prior External Baselines | Trade-off vs. External | Trade-off vs. VerifyHash `v1.3.0` (`11,271 @ d28`) |
| :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| `circuits/bin_poly_mult_128_11430_d17.slp` | **11,430** (`3,888A + 7,542X`) | **17** | 1 | `11,464` (`3,888A + 7,576X`) @ `d=16` (`M128.slp`, `Swapnil-jain/gf2m-circuits`, Oct 2026); `11,486` (Bernstein 2009) | **−34 gates** vs. `11,464 @ d16` (trades `+1` depth); `−56` vs. `11,486` | **−11 depth**, `+159` gates (`+1,080` AND) vs. `11,271 @ d28` |

Combined `Bin-poly-mult-128` Pareto curve (external + VerifyHash): `11,464 @ d16` (Jain) · `11,430 @ d17` (`v1.4.0`) · `11,271 @ d28` (`v1.3.0`, 2,808 AND).

## Attribution

- **128-bit binary polynomial multiplication (`Bin-poly-mult-128`):** Prior published explicit gate counts are `11,486` in Daniel J. Bernstein (*Fast multiplication and its applications*, 2009) and `11,464` (`3,888 AND + 7,576 XOR`, depth `16`) in Swapnil Jain (*Smaller Gate Counts for Polynomial-Basis Binary-Field Multipliers*, Oct 2026, `Swapnil-jain/gf2m-circuits`, `multipliers/circuits/M128.slp`, building on Cenk & Hasan, ePrint 2015/094).
- **GF(2^128) GHASH:** External baseline `11,972 = 3,888 AND + 8,084 XOR @ depth 20` is `multipliers/contrib/circuits/ghash_base.slp` contributed by `ahrazzle` (Aska Digital) to `Swapnil-jain/gf2m-circuits` (Oct 2026).

## Independent Verification (Exact Proof Over All 2^256 Inputs)

```bash
python3 verify_128bit_v140.py
sha256sum -c SHA256SUMS
```

`verify_128bit_v140.py` proves each circuit over all 2^256 input pairs by checking:
1. Strict `AND-depth = 1` GF(2)-bilinearity (every `AND` multiplies a pure `X`-linear wire by a pure `Y`-linear wire; `P(0, y) = 0` and `P(x, 0) = 0` across all 128 basis vectors; zero unused gates).
2. Exact agreement on all `128 × 128 = 16,384` bilinear basis pairs `(x^i, y^j)`.
3. `1,024` concrete random and corner 128-bit input pairs, plus a must-fail gate-mutation control.

## License

MIT — Copyright (c) 2026 VerifyHash (`https://verifyhash.com`).
