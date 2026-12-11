# `verifyhash/gf2m-multipliers` — v1.2.0 Additions (`GF(2^128)` AES-GCM GHASH Multipliers)

**Published by [VerifyHash](https://verifyhash.com)**

Three strictly smaller two-input Boolean straight-line programs (`AND` + `XOR`, **AND-depth 1**) for polynomial-basis multiplication in the **AES-GCM GHASH field** $\mathrm{GF}(2^{128}) = \mathbb{F}_2[x] / (x^{128} + x^7 + x^2 + x + 1)$ (`0x100000000000000000000000000000087`), extending `verifyhash/gf2m-multipliers` (`v1.0.0` `doi:10.5281/zenodo.25080639`, `v1.1.0` `doi:10.5281/zenodo.25083639`).

## Summary of New v1.2.0 `GF(2^128)` GHASH Circuits

Bit convention: plain polynomial basis (`x0` = constant term $1$, `x127` = $x^{127}$), matching the `ghash_base.slp` convention in `Swapnil-jain/gf2m-circuits` (`multipliers/contrib/`). *(Note: NIST SP 800-38D GCM uses reflected bit-ordering, which is a wire permutation of the same gate count and depth.)*

| Circuit File | Target Field | Gates (`AND + XOR`) | Depth | AND-Depth | Prior Published Baseline (`Swapnil-jain/gf2m-circuits`, `ahrazzle` Oct 2026) | Improvement |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `circuits/gf2_128_ghash_11881_d20.slp` | $\mathrm{GF}(2^{128})$ GHASH (`0x100...087`) | **11,881** (`3,888A + 7,993X`) | **20** | 1 | `11,972` (`3,888A + 8,084X`) @ `d=20` | **-91 gates (-91 XOR) at identical depth 20** |
| `circuits/gf2_128_ghash_11874_d21.slp` | $\mathrm{GF}(2^{128})$ GHASH (`0x100...087`) | **11,874** (`3,888A + 7,986X`) | **21** | 1 | `11,972` (`3,888A + 8,084X`) @ `d=20` | **-98 gates (-98 XOR)** |
| `circuits/gf2_128_ghash_11869_d23.slp` | $\mathrm{GF}(2^{128})$ GHASH (`0x100...087`) | **11,869** (`3,888A + 7,981X`) | **23** | 1 | `11,972` (`3,888A + 8,084X`) @ `d=20` | **-103 gates (-103 XOR)** |

*(Attribution: Baseline `11,972 = 3,888 AND + 8,084 XOR @ depth 20` is `multipliers/contrib/circuits/ghash_base.slp` contributed by `ahrazzle` to S. Jain's `gf2m-circuits` repository in October 2026.)*

## Independent Verification (Exact Proof Over All $2^{256}$ Inputs)

```bash
python3 verify_ghash128_circuits.py
sha256sum -c SHA256SUMS
```

`verify_ghash128_circuits.py` checks:
1. Strict `AND-depth = 1` bilinear structure (every `AND` multiplies a pure `X`-linear wire by a pure `Y`-linear wire; every output `z0..z127` is a pure XOR-sum of `AND` outputs; zero unused gates).
2. Exact equality on all $128 \times 128 = 16{,}384$ bilinear basis pairs $(x^i, y^j)$, which by $\mathbb{F}_2$-bilinearity proves correctness on **all $2^{256}$ input pairs**.
3. `1,000` concrete random & corner (`0`, `2^128 - 1`) 128-bit input pairs, plus must-fail mutation controls.

## License

MIT — Copyright (c) 2026 VerifyHash (`https://verifyhash.com`).
