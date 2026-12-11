#!/usr/bin/env python3
"""
Standalone exhaustive verifier for GF(2^8) AES field multiplier circuits
(irreducible polynomial x^8 + x^4 + x^3 + x + 1, 0x11B).
Zero third-party dependencies (Python 3 standard library only).
"""

import hashlib
import os
import sys


def gf256_mul(a: int, b: int, poly: int = 0x11B) -> int:
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= poly & 0xFF
        b >>= 1
    return r


def parse_slp(path: str):
    gates = []
    outs = {}
    defined = {f"A{i}" for i in range(8)} | {f"B{i}" for i in range(8)}
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("=")]
            if len(parts) != 2:
                raise ValueError(f"{path}:{lineno}: invalid assignment")
            lhs, rhs = parts
            if "^" in rhs:
                a, b = [x.strip() for x in rhs.split("^")]
                if a not in defined or b not in defined:
                    raise ValueError(f"{path}:{lineno}: forward/undefined ref ({a}, {b})")
                if lhs in defined:
                    raise ValueError(f"{path}:{lineno}: duplicate definition {lhs}")
                gates.append((lhs, "^", a, b))
                defined.add(lhs)
            elif "&" in rhs:
                a, b = [x.strip() for x in rhs.split("&")]
                if a not in defined or b not in defined:
                    raise ValueError(f"{path}:{lineno}: forward/undefined ref ({a}, {b})")
                if lhs in defined:
                    raise ValueError(f"{path}:{lineno}: duplicate definition {lhs}")
                gates.append((lhs, "&", a, b))
                defined.add(lhs)
            else:
                if rhs not in defined:
                    raise ValueError(f"{path}:{lineno}: undefined output ref {rhs}")
                outs[lhs] = rhs
    if sorted(outs.keys()) != [f"C{i}" for i in range(8)]:
        raise ValueError(f"{path}: outputs must be C0..C7, got {sorted(outs.keys())}")
    return gates, outs


def evaluate_exhaustive(gates, outs, poly: int = 0x11B, mutate_gate: int = -1) -> bool:
    """Bit-sliced exhaustive check over all 256 x 256 = 65,536 (a, b) input pairs."""
    b_bits = [sum(((b >> i) & 1) << b for b in range(256)) for i in range(8)]
    all1 = (1 << 256) - 1
    for a in range(256):
        val = {f"A{i}": (all1 if ((a >> i) & 1) else 0) for i in range(8)}
        for i in range(8):
            val[f"B{i}"] = b_bits[i]
        for idx, (lhs, op, x, y) in enumerate(gates):
            res = (val[x] ^ val[y]) if op == "^" else (val[x] & val[y])
            if idx == mutate_gate:
                res ^= all1
            val[lhs] = res
        c_vecs = [val[outs[f"C{i}"]] for i in range(8)]
        for b in range(256):
            got = sum((((c_vecs[i] >> b) & 1) << i) for i in range(8))
            if got != gf256_mul(a, b, poly):
                return False
    return True


def circuit_stats(gates, outs):
    n_and = sum(1 for _, op, _, _ in gates if op == "&")
    n_xor = sum(1 for _, op, _, _ in gates if op == "^")
    dep = {f"A{i}": 0 for i in range(8)}
    dep.update({f"B{i}": 0 for i in range(8)})
    adep = dict(dep)
    for lhs, op, a, b in gates:
        dep[lhs] = 1 + max(dep[a], dep[b])
        adep[lhs] = (1 if op == "&" else 0) + max(adep[a], adep[b])
    out_depths = [dep[outs[f"C{i}"]] for i in range(8)]
    max_depth = max(out_depths)
    and_depth = max(adep[outs[f"C{i}"]] for i in range(8))
    return len(gates), n_and, n_xor, max_depth, and_depth, out_depths


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    expected = [
        ("circuits/gf256_aes_107_d9.slp", 107, 36, 71, 9, 1),
        ("circuits/gf256_aes_108_d8.slp", 108, 36, 72, 8, 1),
        ("circuits/gf256_aes_109_d7.slp", 109, 36, 73, 7, 1),
        ("circuits/gf256_aes_112_d6.slp", 112, 36, 76, 6, 1),
    ]
    all_ok = True
    for rel, exp_tot, exp_and, exp_xor, exp_d, exp_ad in expected:
        path = os.path.join(base, rel)
        gates, outs = parse_slp(path)
        tot, n_and, n_xor, max_d, and_d, out_deps = circuit_stats(gates, outs)
        assert (tot, n_and, n_xor, max_d, and_d) == (exp_tot, exp_and, exp_xor, exp_d, exp_ad), (
            f"{rel}: stat mismatch got {(tot, n_and, n_xor, max_d, and_d)}"
        )
        ok_main = evaluate_exhaustive(gates, outs, poly=0x11B)
        # Must-fail controls: wrong irreducible polynomial (0x11D) and 1-gate bit-flip
        ok_wrong_poly = not evaluate_exhaustive(gates, outs, poly=0x11D)
        ok_mutant = not evaluate_exhaustive(gates, outs, poly=0x11B, mutate_gate=len(gates) - 1)
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
        status = "PASS" if (ok_main and ok_wrong_poly and ok_mutant) else "FAIL"
        if status != "PASS":
            all_ok = False
        print(
            f"[{status}] {rel:30s} | {tot:3d} gates ({n_and} AND + {n_xor} XOR) | "
            f"depth={max_d} (AND-depth={and_d}) | out_deps={out_deps} | "
            f"65536/65536 + controls OK | sha256:{sha}"
        )
    if not all_ok:
        sys.exit(1)
    print("\nALL CIRCUITS VERIFIED 65,536 / 65,536 EXHAUSTIVELY + MUST-FAIL CONTROLS PASSED.")


if __name__ == "__main__":
    main()
