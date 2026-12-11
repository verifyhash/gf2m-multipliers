# `verifyhash/gf2m-multipliers` — v1.3.0 Additions (`Bin-poly-mult-128` & `GF(2^128)` AES-GCM GHASH)

**Published by [VerifyHash](https://verifyhash.com)**

Four strictly smaller two-input Boolean straight-line programs (`AND` + `XOR`, **AND-depth 1**) for 128-bit binary polynomial multiplication (`Bin-poly-mult-128`) and AES-GCM **GHASH** field multiplication in $\mathrm{GF}(2^{128}) = \mathbb{F}_2[x] / (x^{128} + x^7 + x^2 + x + 1)$ (`0x100000000000000000000000000000087`), extending `verifyhash/gf2m-multipliers` (`v1.0.0` `doi:10.5281/zenodo.25080639`, `v1.1.0` `doi:10.5281/zenodo.25083639`, `v1.2.0` `doi:10.5281/zenodo.25084650`).

## Summary of New v1.3.0 Circuits

### 1. `Bin-poly-mult-128` ($128 \times 128 \to 255$-bit polynomial product over $\mathbb{F}_2[x]$)

| Circuit File | Gates (`AND + XOR`) | Depth | AND-Depth | Prior Published Baseline | Improvement |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `circuits/bin_poly_mult_128_11271_d28.slp` | **11,271** (`2,808A + 8,463X`) | **28** | 1 | `11,464` (`Swapnil-jain/gf2m-circuits`, Oct 2026); `11,486` (Bernstein 2009 table) | **-193 total gates (-1,080 AND vs 3,888A Karatsuba) vs 11,464; -215 vs 11,486** |

### 2. $\mathrm{GF}(2^{128})$ AES-GCM GHASH ($x^{128} + x^7 + x^2 + x + 1$)

Bit convention: plain polynomial basis (`x0` = constant term $1$, `x127` = $x^{127}$), matching `multipliers/contrib/circuits/ghash_base.slp` in `Swapnil-jain/gf2m-circuits` (contributed by `ahrazzle` / Aska Digital, Oct 2026). *(NIST SP 800-38D GCM uses reflected bit-ordering, which is a wire permutation of identical gate count and depth.)*

| Circuit File | Gates (`AND + XOR`) | Depth | AND-Depth | Prior External Baseline (`ghash_base.slp`, Oct 2026) | Improvement vs External (`11,972 @ d20`) | Improvement vs Our `v1.2.0` (`11,869 @ d23` / `11,881 @ d20`) |
| :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| `circuits/gf2_128_ghash_11719_d20.slp` | **11,719** (`3,888A + 7,831X`) | **20** | 1 | `11,972` (`3,888A + 8,084X`) @ `d=20` | **-253 gates at identical depth 20** | **-162 gates at identical depth 20** |
| `circuits/gf2_128_ghash_11718_d21.slp` | **11,718** (`3,888A + 7,830X`) | **21** | 1 | `11,972` (`3,888A + 8,084X`) @ `d=20` | **-254 gates** (depth trade-off: +1) | **-156 gates at identical depth 21** |
| `circuits/gf2_128_ghash_11716_d22.slp` | **11,716** (`3,888A + 7,828X`) | **22** | 1 | `11,972` (`3,888A + 8,084X`) @ `d=20` | **-256 gates** (depth trade-off: +2) | **-153 gates and 1 level shallower** |

## Attribution

- **128-bit binary polynomial multiplication (`Bin-poly-mult-128`):** Prior published explicit gate counts are `11,486` in Daniel J. Bernstein (*Fast multiplication and its applications*, 2009) and `11,464` in Swapnil Jain (*Smaller Gate Counts for Polynomial-Basis Binary-Field Multipliers*, Oct 2026, `Swapnil-jain/gf2m-circuits`, building on Cenk & Hasan, ePrint 2015/094).
- **$\mathrm{GF}(2^{128})$ GHASH:** External baseline `11,972 = 3,888 AND + 8,084 XOR @ depth 20` is `multipliers/contrib/circuits/ghash_base.slp` contributed by `ahrazzle` (Aska Digital) to `Swapnil-jain/gf2m-circuits` (Oct 2026). Previous VerifyHash `v1.2.0` (`doi:10.5281/zenodo.25084650`) achieved `11,881 @ d20` and `11,869 @ d23`.

## Independent Verification (Exact Proof Over All $2^{256}$ Inputs)

```bash
python3 verify_128bit_v130.py
sha256sum -c SHA256SUMS
```

`verify_128bit_v130.py` proves each circuit over all $2^{256}$ input pairs by checking:
1. Strict `AND-depth = 1` $\mathbb{F}_2$-bilinearity (every `AND` multiplies a pure `X`-linear wire by a pure `Y`-linear wire; `P(0, y) = 0` and `P(x, 0) = 0` across all 128 basis vectors; zero unused gates).
2. Exact agreement on all $128 \times 128 = 16{,}384$ bilinear basis pairs $(x^i, y^j)$.
3. `1,024` concrete random and corner 128-bit input pairs, plus a must-fail gate-mutation control.

## License

MIT — Copyright (c) 2026 VerifyHash (`https://verifyhash.com`).
