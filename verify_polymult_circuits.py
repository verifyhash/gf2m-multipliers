#!/usr/bin/env python3
"""
Standalone exact symbolic (ANF) + randomized concrete verifier for unreduced
GF(2)[x] binary polynomial multiplier circuits (Bin-poly-mult-16, Bin-poly-mult-18).
Zero third-party dependencies (Python 3 standard library only).

Verifies:
  - Exact gate counts (AND, XOR, total), gate depth, AND-depth, zero unused gates.
  - Exact algebraic normal form (ANF) symbolic proof over GF(2) (proving ALL 2^(2n) inputs).
  - 20,005 concrete random + corner checks and must-fail mutation controls per circuit.
"""

import hashlib
import os
import random
import re
import sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "circuits")


def parse_slp(path, in_a_pfx, in_b_pfx, out_pfx, n_in, n_out):
    gates = []     # (dst, op, a, b) where op in ('^', '&')
    aliases = {}   # out_name -> src_name
    defined = {f"{in_a_pfx}{i}" for i in range(n_in)} | {f"{in_b_pfx}{i}" for i in range(n_in)}
    depth = {v: 0 for v in defined}
    and_depth = {v: 0 for v in defined}
    used = set()

    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^(\w+)\s*=\s*(\w+)\s*([\^&])\s*(\w+)$", line)
            if m:
                dst, a, op, b = m.groups()
                assert a in defined and b in defined, f"Undefined wire in {path}: {line}"
                assert dst not in defined, f"Redefined wire in {path}: {line}"
                gates.append((dst, op, a, b))
                defined.add(dst)
                used.add(a)
                used.add(b)
                depth[dst] = 1 + max(depth[a], depth[b])
                and_depth[dst] = (1 if op == "&" else 0) + max(and_depth[a], and_depth[b])
            else:
                m2 = re.match(r"^(\w+)\s*=\s*(\w+)$", line)
                assert m2, f"Unparseable line in {path}: {line}"
                dst, src = m2.groups()
                assert src in defined, f"Undefined alias wire in {path}: {line}"
                aliases[dst] = src
                used.add(src)
                depth[dst] = depth[src]
                and_depth[dst] = and_depth[src]

    out_wires = [aliases.get(f"{out_pfx}{k}", f"{out_pfx}{k}") for k in range(n_out)]
    for w in out_wires:
        assert w in defined, f"Missing output {w} in {path}"
        used.add(w)

    unused = [dst for (dst, _, _, _) in gates if dst not in used]
    assert not unused, f"Unused gates in {path}: {unused[:5]}"

    n_and = sum(1 for (_, op, _, _) in gates if op == "&")
    n_xor = sum(1 for (_, op, _, _) in gates if op == "^")
    max_d = max(depth[w] for w in out_wires)
    max_ad = max(and_depth[w] for w in out_wires)
    return gates, out_wires, n_and, n_xor, max_d, max_ad


def ref_poly_mul(a: int, b: int, n: int) -> int:
    res = 0
    for i in range(n):
        if (b >> i) & 1:
            res ^= a << i
    return res


def verify_exact_anf(gates, out_wires, in_a_pfx, in_b_pfx, n_in, n_out, mutate_gate: int = -1) -> bool:
    """Exact symbolic ANF equivalence check over GF(2) for AND-depth-1 circuits."""
    M = 2 * n_in
    pair_idx = {}
    idx = M + 1
    for p in range(M):
        for q in range(p + 1, M):
            pair_idx[(p, q)] = idx
            idx += 1

    env_lin = {}
    env_anf = {}
    for i in range(n_in):
        wa, wb = f"{in_a_pfx}{i}", f"{in_b_pfx}{i}"
        env_lin[wa] = 1 << i
        env_anf[wa] = 1 << (1 + i)
        env_lin[wb] = 1 << (n_in + i)
        env_anf[wb] = 1 << (1 + n_in + i)

    for gidx, (dst, op, a, b) in enumerate(gates):
        if op == "^":
            anf = env_anf[a] ^ env_anf[b]
            if a in env_lin and b in env_lin:
                env_lin[dst] = env_lin[a] ^ env_lin[b]
        else:
            if a not in env_lin or b not in env_lin:
                return False
            la, lb = env_lin[a], env_lin[b]
            anf = 0
            pa = [p for p in range(M) if (la >> p) & 1]
            pb = [q for q in range(M) if (lb >> q) & 1]
            for p in pa:
                for q in pb:
                    if p == q:
                        anf ^= 1 << (1 + p)
                    else:
                        u, v = (p, q) if p < q else (q, p)
                        anf ^= 1 << pair_idx[(u, v)]
        if gidx == mutate_gate:
            anf ^= 1
        env_anf[dst] = anf

    ref_anf = [0] * n_out
    for i in range(n_in):
        for j in range(n_in):
            bit_pos = pair_idx[(i, n_in + j)]
            ref_anf[i + j] ^= 1 << bit_pos

    for k in range(n_out):
        if env_anf[out_wires[k]] != ref_anf[k]:
            return False
    return True


def eval_batch(gates, out_wires, in_a_pfx, in_b_pfx, n_in, n_out, As, Bs):
    env = {}
    for i in range(n_in):
        ma = 0
        mb = 0
        for idx, (a, b) in enumerate(zip(As, Bs)):
            if (a >> i) & 1:
                ma |= 1 << idx
            if (b >> i) & 1:
                mb |= 1 << idx
        env[f"{in_a_pfx}{i}"] = ma
        env[f"{in_b_pfx}{i}"] = mb
    for dst, op, a, b in gates:
        env[dst] = (env[a] ^ env[b]) if op == "^" else (env[a] & env[b])
    outs = [0] * len(As)
    for k, w in enumerate(out_wires):
        v = env[w]
        for idx in range(len(As)):
            if (v >> idx) & 1:
                outs[idx] |= 1 << k
    return outs


def main():
    specs = [
        ("bin_poly_mult_16_349_d7.slp", "x", "y", "z", 16, 31, 144, 205, 7),
        ("bin_poly_mult_18_441_d8.slp", "x", "y", "z", 18, 35, 162, 279, 8),
        ("bin_poly_mult_18_454_d7.slp", "x", "y", "z", 18, 35, 162, 292, 7),
    ]
    all_ok = True
    for fname, in_a, in_b, out_p, n_in, n_out, exp_and, exp_xor, exp_d in specs:
        path = os.path.join(BASE, fname)
        gates, out_wires, n_and, n_xor, max_d, max_ad = parse_slp(path, in_a, in_b, out_p, n_in, n_out)
        assert (n_and, n_xor, max_d, max_ad) == (exp_and, exp_xor, exp_d, 1), (
            f"{fname}: got {n_and}A+{n_xor}X @ d{max_d} (ad={max_ad})"
        )
        ok_anf = verify_exact_anf(gates, out_wires, in_a, in_b, n_in, n_out)
        ok_mut = not verify_exact_anf(gates, out_wires, in_a, in_b, n_in, n_out, mutate_gate=len(gates) - 1)

        rng = random.Random(20261211 + n_in)
        mask = (1 << n_in) - 1
        As = [0, 1, mask, 0, mask] + [rng.randrange(1 << n_in) for _ in range(20000)]
        Bs = [0, 0, 0, mask, mask] + [rng.randrange(1 << n_in) for _ in range(20000)]
        ok_conc = True
        for s in range(0, len(As), 2000):
            got = eval_batch(gates, out_wires, in_a, in_b, n_in, n_out, As[s:s + 2000], Bs[s:s + 2000])
            for a, b, g in zip(As[s:s + 2000], Bs[s:s + 2000], got):
                if g != ref_poly_mul(a, b, n_in):
                    ok_conc = False
                    break

        ok = ok_anf and ok_mut and ok_conc
        if not ok:
            all_ok = False
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
        print(
            f"[{'PASS' if ok else 'FAIL'}] circuits/{fname:28s} | {n_and + n_xor:3d}g "
            f"({n_and:3d}A + {n_xor:3d}X) | d={max_d} (AND-d=1) | "
            f"exact ANF (all 2^{2 * n_in}) + 20,005 concrete + control OK | sha256:{sha}"
        )
    if not all_ok:
        sys.exit(1)
    print("\nALL 3 UNREDUCED BINARY POLYNOMIAL MULTIPLIERS VERIFIED BY EXACT ANF + CONCRETE CHECKS + CONTROLS.")


if __name__ == "__main__":
    main()
