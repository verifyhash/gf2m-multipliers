#!/usr/bin/env python3
"""
Standalone exact symbolic (ANF) + randomized concrete verifier for
polynomial-basis binary-field multiplier circuits over GF(2^9)..GF(2^12).
Zero third-party dependencies (Python 3 standard library only).
"""

import hashlib
import os
import random
import sys


def gf_mul(a: int, b: int, deg: int, poly: int) -> int:
    r = 0
    hi_bit = 1 << (deg - 1)
    mask = (1 << deg) - 1
    for _ in range(deg):
        if b & 1:
            r ^= a
        hi = a & hi_bit
        a = (a << 1) & mask
        if hi:
            a ^= poly & mask
        b >>= 1
    return r


def parse_slp(path: str, deg: int):
    gates = []
    outs = {}
    defined = {f"A{i}" for i in range(deg)} | {f"B{i}" for i in range(deg)}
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
    if sorted(outs.keys()) != sorted([f"C{i}" for i in range(deg)]):
        raise ValueError(f"{path}: outputs mismatch")
    return gates, outs


def circuit_stats(gates, outs, deg: int):
    n_and = sum(1 for _, op, _, _ in gates if op == "&")
    n_xor = sum(1 for _, op, _, _ in gates if op == "^")
    dep = {f"A{i}": 0 for i in range(deg)}
    dep.update({f"B{i}": 0 for i in range(deg)})
    adep = dict(dep)
    for lhs, op, a, b in gates:
        dep[lhs] = 1 + max(dep[a], dep[b])
        adep[lhs] = (1 if op == "&" else 0) + max(adep[a], adep[b])
    max_d = max(dep[outs[f"C{i}"]] for i in range(deg))
    and_d = max(adep[outs[f"C{i}"]] for i in range(deg))
    return len(gates), n_and, n_xor, max_d, and_d


def verify_exact_anf(gates, outs, deg: int, poly: int, mutate_gate: int = -1) -> bool:
    """
    Exact Algebraic Normal Form (ANF) proof over F_2[A_0..A_{m-1}, B_0..B_{m-1}].
    Because every AND gate multiplies a pure A-linear form by a pure B-linear form
    and all other gates are XOR, exact ANF equality proves exact correctness over
    all 2^(2*deg) input pairs with zero approximation.
    """
    linA = {f"A{i}": 1 << i for i in range(deg)}
    linA.update({f"B{i}": 0 for i in range(deg)})
    linB = {f"B{i}": 1 << i for i in range(deg)}
    linB.update({f"A{i}": 0 for i in range(deg)})
    bil = {f"A{i}": 0 for i in range(deg)}
    bil.update({f"B{i}": 0 for i in range(deg)})

    for idx, (lhs, op, a, b) in enumerate(gates):
        if op == "^":
            la = linA[a] ^ linA[b]
            lb = linB[a] ^ linB[b]
            bi = bil[a] ^ bil[b]
        else:
            if bil[a] != 0 or bil[b] != 0:
                return False
            if linB[a] == 0 and linA[b] == 0:
                ma, mb = linA[a], linB[b]
            elif linA[a] == 0 and linB[b] == 0:
                ma, mb = linA[b], linB[a]
            else:
                return False
            bi = 0
            for i in range(deg):
                if (ma >> i) & 1:
                    for j in range(deg):
                        if (mb >> j) & 1:
                            bi ^= 1 << (i * deg + j)
            la, lb = 0, 0
        if idx == mutate_gate:
            bi ^= 1
        linA[lhs], linB[lhs], bil[lhs] = la, lb, bi

    exp_bil = [0] * deg
    for i in range(deg):
        for j in range(deg):
            prod = gf_mul(1 << i, 1 << j, deg, poly)
            for k in range(deg):
                if (prod >> k) & 1:
                    exp_bil[k] ^= 1 << (i * deg + j)
    for k in range(deg):
        o = outs[f"C{k}"]
        if linA[o] != 0 or linB[o] != 0 or bil[o] != exp_bil[k]:
            return False
    return True


def verify_concrete_random(gates, outs, deg: int, poly: int, trials: int = 20000) -> bool:
    """Bit-sliced concrete check over `trials` random (a, b) input pairs."""
    rng = random.Random(20261211 + deg * 97 + poly)
    mask = (1 << deg) - 1
    batch = 256
    for _ in range((trials + batch - 1) // batch):
        a_list = [rng.randint(0, mask) for _ in range(batch)]
        b_list = [rng.randint(0, mask) for _ in range(batch)]
        val = {}
        for i in range(deg):
            val[f"A{i}"] = sum((((a_list[t] >> i) & 1) << t) for t in range(batch))
            val[f"B{i}"] = sum((((b_list[t] >> i) & 1) << t) for t in range(batch))
        for lhs, op, x, y in gates:
            val[lhs] = (val[x] ^ val[y]) if op == "^" else (val[x] & val[y])
        c_vecs = [val[outs[f"C{i}"]] for i in range(deg)]
        for t in range(batch):
            got = sum((((c_vecs[i] >> t) & 1) << i) for i in range(deg))
            if got != gf_mul(a_list[t], b_list[t], deg, poly):
                return False
    return True


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    # (relpath, deg, poly, wrong_poly, exp_tot, exp_and, exp_xor, exp_d, exp_ad)
    specs = [
        ("circuits/gf512_940_140_d6.slp",    9,  0x211,  0x203, 140, 57,  83, 6, 1),
        ("circuits/gf1024_1030_165_d9.slp", 10,  0x409,  0x405, 165, 63, 102, 9, 1),
        ("circuits/gf1024_0x409_165_d8.slp", 10, 0x409,  0x405, 165, 63, 102, 8, 1),
        ("circuits/gf1024_1030_167_d8.slp", 10,  0x409,  0x405, 167, 66, 101, 8, 1),
        ("circuits/gf1024_1030_169_d7.slp", 10,  0x409,  0x405, 169, 66, 103, 7, 1),
        ("circuits/gf2048_1120_197_d9.slp", 11,  0x805,  0x809, 197, 74, 123, 9, 1),
        ("circuits/gf2048_1120_198_d8.slp", 11,  0x805,  0x809, 198, 74, 124, 8, 1),
        ("circuits/gf4096_1230_207_d7.slp", 12, 0x1009, 0x1053, 207, 81, 126, 7, 1),
    ]
    all_ok = True
    for rel, deg, poly, wpoly, etot, eand, exor, ed, ead in specs:
        path = os.path.join(base, rel)
        gates, outs = parse_slp(path, deg)
        tot, n_and, n_xor, max_d, and_d = circuit_stats(gates, outs, deg)
        assert (tot, n_and, n_xor, max_d, and_d) == (etot, eand, exor, ed, ead), (
            f"{rel}: stat mismatch got {(tot, n_and, n_xor, max_d, and_d)}"
        )
        ok_anf = verify_exact_anf(gates, outs, deg, poly)
        ok_rand = verify_concrete_random(gates, outs, deg, poly, trials=20000)
        ok_wrong = not verify_exact_anf(gates, outs, deg, wpoly)
        ok_mut = not verify_exact_anf(gates, outs, deg, poly, mutate_gate=len(gates) - 1)
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
        ok = ok_anf and ok_rand and ok_wrong and ok_mut
        if not ok:
            all_ok = False
        print(
            f"[{'PASS' if ok else 'FAIL'}] {rel:32s} | GF(2^{deg:2d}) 0x{poly:x} | "
            f"{tot:3d} gates ({n_and} AND + {n_xor} XOR) | d={max_d} (AND-d={and_d}) | "
            f"exact ANF (all 2^{2*deg}) + 20k concrete + controls OK | sha256:{sha}"
        )
    if not all_ok:
        sys.exit(1)
    print(f"\nALL {len(specs)} BINARY-FIELD CIRCUITS VERIFIED BY EXACT SYMBOLIC ANF PROOF + {len(specs)*20000:,} CONCRETE CHECKS + CONTROLS.")


if __name__ == "__main__":
    main()
