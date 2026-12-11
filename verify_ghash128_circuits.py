#!/usr/bin/env python3
"""
Zero-Dependency Independent Verifier for VerifyHash GF(2^128) GHASH Multipliers.
Field: GF(2^128) = GF(2)[x] / (x^128 + x^7 + x^2 + x + 1)  (0x100000000000000000000000000000087)
Bit convention: plain polynomial basis (x0 = constant term 1, x127 = x^127).

Proof of correctness over ALL 2^256 input pairs:
  1. Verifies strict AND-depth 1 bilinear structure (every AND gate multiplies a pure X-linear
     wire by a pure Y-linear wire; every output z_k is a pure XOR-sum of AND-gate products).
  2. By GF(2)-bilinearity, two bilinear maps on GF(2)^128 x GF(2)^128 are identical on all
     2^256 input pairs iff they agree on all 128 x 128 = 16,384 basis pairs (x^i, y^j).
  3. Checks all 16,384/16,384 basis pairs, plus 1,000 concrete random/corner 128-bit tests,
     zero unused gates, exact gate/AND/XOR/depth/AND-depth counts, and a must-fail mutation control.
"""
import pathlib
import random
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
MOD_POLY = (1 << 128) | (1 << 7) | (1 << 2) | (1 << 1) | 1

EXPECTED = [
    ("circuits/gf2_128_ghash_11869_d23.slp", 11869, 3888, 7981, 23, 1),
    ("circuits/gf2_128_ghash_11874_d21.slp", 11874, 3888, 7986, 21, 1),
    ("circuits/gf2_128_ghash_11881_d20.slp", 11881, 3888, 7993, 20, 1),
]


def gf128_mul_ref(a: int, b: int) -> int:
    res = 0
    for i in range(128):
        if (b >> i) & 1:
            res ^= a << i
    for deg in range(254, 127, -1):
        if (res >> deg) & 1:
            res ^= MOD_POLY << (deg - 128)
    return res


def parse_slp(path: pathlib.Path):
    gates = []
    outputs = {}
    for raw in path.read_text().splitlines():
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        m = re.match(r"^(\w+)\s*=\s*(\w+)\s*([\^&])\s*(\w+)$", ln)
        if m:
            gates.append((m.group(1), m.group(3), m.group(2), m.group(4)))
            continue
        m2 = re.match(r"^(z\d+)\s*=\s*(\w+)$", ln)
        if m2:
            outputs[int(m2.group(1)[1:])] = m2.group(2)
            continue
        raise ValueError(f"Unparsed line in {path.name}: {ln}")
    return gates, outputs


def verify_circuit(path: pathlib.Path, exp_g: int, exp_a: int, exp_x: int, exp_d: int, exp_ad: int, mutate_first_and: bool = False):
    gates, outputs = parse_slp(path)
    if mutate_first_and:
        for idx, (lhs, op, a, b) in enumerate(gates):
            if op == "&":
                gates[idx] = (lhs, op, a, "y0" if b != "y0" else "y1")
                break

    assert len(outputs) == 128, f"Expected 128 outputs, got {len(outputs)}"

    depth = {f"x{i}": 0 for i in range(128)}
    depth.update({f"y{i}": 0 for i in range(128)})
    and_depth = {k: 0 for k in depth}
    kind = {f"x{i}": "X" for i in range(128)}
    kind.update({f"y{i}": "Y" for i in range(128)})
    defined = set(depth.keys())
    used = set()
    n_and = n_xor = 0

    for lhs, op, a, b in gates:
        assert a in defined and b in defined, f"Undefined input wire in {lhs} = {a} {op} {b}"
        assert lhs not in defined, f"Duplicate wire {lhs}"
        defined.add(lhs)
        used.add(a)
        used.add(b)
        depth[lhs] = max(depth[a], depth[b]) + 1
        if op == "&":
            n_and += 1
            and_depth[lhs] = max(and_depth[a], and_depth[b]) + 1
            assert (kind[a] == "X" and kind[b] == "Y") or (kind[a] == "Y" and kind[b] == "X"), \
                f"Non-bilinear AND gate {lhs}"
            kind[lhs] = "XY"
        else:
            n_xor += 1
            and_depth[lhs] = max(and_depth[a], and_depth[b])
            assert kind[a] == kind[b], f"Mixed wire kinds in XOR gate {lhs}: {kind[a]} vs {kind[b]}"
            kind[lhs] = kind[a]

    for i in range(128):
        w = outputs[i]
        assert w in defined and kind[w] == "XY", f"Output z{i} invalid or non-bilinear"
        used.add(w)

    unused = [lhs for lhs, _, _, _ in gates if lhs not in used]
    max_d = max(depth[outputs[i]] for i in range(128))
    max_ad = max(and_depth[outputs[i]] for i in range(128))

    if not mutate_first_and:
        assert len(gates) == exp_g, f"Gate count {len(gates)} != {exp_g}"
        assert n_and == exp_a, f"AND count {n_and} != {exp_a}"
        assert n_xor == exp_x, f"XOR count {n_xor} != {exp_x}"
        assert max_d == exp_d, f"Depth {max_d} != {exp_d}"
        assert max_ad == exp_ad, f"AND-depth {max_ad} != {exp_ad}"
        assert len(unused) == 0, f"Found {len(unused)} unused gates"

    # Exact 128 x 128 = 16,384 bilinear basis proof (proves ALL 2^256 input pairs!)
    x_val = {f"x{i}": (1 << i) for i in range(128)}
    y_val = {f"y{j}": (1 << j) for j in range(128)}
    and_gates = []
    w_gates = []
    for lhs, op, a, b in gates:
        if op == "^" and kind[lhs] == "X":
            x_val[lhs] = x_val[a] ^ x_val[b]
        elif op == "^" and kind[lhs] == "Y":
            y_val[lhs] = y_val[a] ^ y_val[b]
        elif op == "&":
            if kind[a] == "X":
                and_gates.append((lhs, x_val[a], y_val[b]))
            else:
                and_gates.append((lhs, x_val[b], y_val[a]))
        else:
            w_gates.append((lhs, a, b))

    for j in range(128):
        vals = {}
        mask_j = 1 << j
        for lhs, xv, yv in and_gates:
            vals[lhs] = xv if (yv & mask_j) else 0
        for lhs, a, b in w_gates:
            vals[lhs] = vals[a] ^ vals[b]
        out_bits = [vals[outputs[k]] for k in range(128)]
        for i in range(128):
            got = 0
            for k in range(128):
                if (out_bits[k] >> i) & 1:
                    got |= (1 << k)
            exp = gf128_mul_ref(1 << i, 1 << j)
            if got != exp:
                raise AssertionError(f"Basis mismatch at (x^{i}, y^{j})")

    # 1,000 concrete 128-bit random + corner pairs
    rng = random.Random(20261211)
    N = 1000
    xs = [rng.getrandbits(128) for _ in range(N)]
    ys = [rng.getrandbits(128) for _ in range(N)]
    xs[0], ys[0] = 0, (1 << 128) - 1
    xs[1], ys[1] = (1 << 128) - 1, (1 << 128) - 1
    wire = {}
    for b_idx in range(128):
        xb = yb = 0
        for t in range(N):
            if (xs[t] >> b_idx) & 1:
                xb |= (1 << t)
            if (ys[t] >> b_idx) & 1:
                yb |= (1 << t)
        wire[f"x{b_idx}"] = xb
        wire[f"y{b_idx}"] = yb
    for lhs, op, a, b in gates:
        wire[lhs] = (wire[a] & wire[b]) if op == "&" else (wire[a] ^ wire[b])
    out_w = [wire[outputs[k]] for k in range(128)]
    for t in range(N):
        got = 0
        for k in range(128):
            if (out_w[k] >> t) & 1:
                got |= (1 << k)
        assert got == gf128_mul_ref(xs[t], ys[t]), f"Concrete mismatch at trial {t}"


def main():
    for rel, g, a, x, d, ad in EXPECTED:
        p = BASE / rel
        verify_circuit(p, g, a, x, d, ad, mutate_first_and=False)
        # Must-fail mutation control
        failed_as_expected = False
        try:
            verify_circuit(p, g, a, x, d, ad, mutate_first_and=True)
        except AssertionError:
            failed_as_expected = True
        assert failed_as_expected, f"Mutation control did not fail for {rel}!"
        print(f"[PASS] {p.name:30s} | {g}g ({a}A + {x}X) | d={d} (AND-d={ad}) | 16,384/16,384 basis (all 2^256) + 1,000 concrete + control OK")

    print("\nALL 3 GF(2^128) GHASH CIRCUITS VERIFIED 100% OVER ALL 2^256 INPUTS!")


if __name__ == "__main__":
    main()
