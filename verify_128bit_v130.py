#!/usr/bin/env python3
"""Independent exact 2^256 verifier for VerifyHash v1.3.0 128-bit binary multipliers.

Verifies:
  1. circuits/bin_poly_mult_128_11271_d28.slp (128x128 -> 255-bit GF(2)[x] polynomial product)
  2. circuits/gf2_128_ghash_11719_d20.slp      (GF(2^128) mod x^128 + x^7 + x^2 + x + 1)
  3. circuits/gf2_128_ghash_11718_d21.slp      (GF(2^128) mod x^128 + x^7 + x^2 + x + 1)
  4. circuits/gf2_128_ghash_11716_d22.slp      (GF(2^128) mod x^128 + x^7 + x^2 + x + 1)

Mathematical proof method:
  - Checks strict AND-depth = 1 and pure GF(2)-bilinearity (every AND takes one pure X-linear
    wire and one pure Y-linear wire; zero unused gates; P(0, y) = 0 and P(x, 0) = 0 on all 128
    basis vectors).
  - Evaluates all 128 x 128 = 16,384 bilinear basis pairs (x^i, y^j) in bitsliced form and
    checks exact equality with the reference schoolbook product (and modular reduction for GHASH).
    By GF(2)-bilinearity this proves correctness over all 2^256 input pairs.
  - Additionally checks 1,024 concrete random/corner 128-bit pairs and a must-fail mutation control.
"""
import pathlib
import random
import re
import sys

POLY_GHASH = (1 << 128) | (1 << 7) | (1 << 2) | (1 << 1) | 1

TARGETS = [
    ("circuits/bin_poly_mult_128_11271_d28.slp", "bpm128",   11271, 2808, 8463, 28),
    ("circuits/gf2_128_ghash_11719_d20.slp",     "ghash128", 11719, 3888, 7831, 20),
    ("circuits/gf2_128_ghash_11718_d21.slp",     "ghash128", 11718, 3888, 7830, 21),
    ("circuits/gf2_128_ghash_11716_d22.slp",     "ghash128", 11716, 3888, 7828, 22),
]

RED_TABLE = [0] * 255
for _k in range(255):
    _v = 1 << _k
    for _bit in range(254, 127, -1):
        if (_v >> _bit) & 1:
            _v ^= POLY_GHASH << (_bit - 128)
    RED_TABLE[_k] = _v


def verify_one(path: pathlib.Path, mode: str, exp_g: int, exp_a: int, exp_x: int, exp_d: int) -> None:
    gates = {}
    order = []
    out_map = {}
    with path.open() as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^(\w+)\s*=\s*(\w+)\s*([\^&])\s*(\w+)$", line)
            if m:
                dst, a, op_ch, b = m.groups()
                op = "XOR" if op_ch == "^" else "AND"
                if dst in gates:
                    raise AssertionError(f"Duplicate gate {dst}")
                gates[dst] = (op, a, b)
                order.append(dst)
                continue
            m2 = re.match(r"^z(\d+)\s*=\s*(\w+)$", line)
            if m2:
                out_map[int(m2.group(1))] = m2.group(2)
                continue
            raise AssertionError(f"Unparsed line in {path.name}: {line}")

    n_out = 255 if mode == "bpm128" else 128
    for i in range(n_out):
        if i not in out_map and f"z{i}" in gates:
            out_map[i] = f"z{i}"
    if len(out_map) != n_out:
        raise AssertionError(f"Expected {n_out} outputs, found {len(out_map)}")
    outputs = [out_map[i] for i in range(n_out)]

    depth = {f"x{i}": 0 for i in range(128)}
    depth.update({f"y{i}": 0 for i in range(128)})
    and_depth = dict(depth)
    n_and = n_xor = 0
    for dst in order:
        op, a, b = gates[dst]
        depth[dst] = max(depth[a], depth[b]) + 1
        if op == "AND":
            n_and += 1
            and_depth[dst] = max(and_depth[a], and_depth[b]) + 1
        else:
            n_xor += 1
            and_depth[dst] = max(and_depth[a], and_depth[b])

    max_d = max(depth[w] for w in outputs)
    max_ad = max(and_depth[w] for w in outputs)
    assert len(order) == exp_g, f"gate count {len(order)} != {exp_g}"
    assert n_and == exp_a and n_xor == exp_x, f"({n_and}A+{n_xor}X) != ({exp_a}A+{exp_x}X)"
    assert max_d == exp_d, f"depth {max_d} != {exp_d}"
    assert max_ad == 1, f"AND-depth {max_ad} != 1"

    # Zero unused gates
    used = set()
    stack = list(outputs)
    while stack:
        w = stack.pop()
        if w in used or w not in gates:
            continue
        used.add(w)
        _, a, b = gates[w]
        stack.append(a)
        stack.append(b)
    unused = len(order) - len(used)
    assert unused == 0, f"Found {unused} unused gates"

    # Integer-indexed representation
    name2idx = {f"x{i}": i for i in range(128)}
    name2idx.update({f"y{i}": 128 + i for i in range(128)})
    ops = []
    for k, dst in enumerate(order):
        op, a, b = gates[dst]
        name2idx[dst] = 256 + k
        ops.append((0 if op == "XOR" else 1, name2idx[a], name2idx[b]))
    out_idx = [name2idx[w] for w in outputs]

    # Exact structural bilinearity check
    lin_a = [0] * (256 + len(order))
    lin_b = [0] * (256 + len(order))
    for i in range(128):
        lin_a[i] = 1 << i
        lin_b[128 + i] = 1 << i
    for idx, (op, a, b) in enumerate(ops):
        w = 256 + idx
        if op == 0:
            lin_a[w] = lin_a[a] ^ lin_a[b]
            lin_b[w] = lin_b[a] ^ lin_b[b]
        else:
            ok1 = (lin_b[a] == 0 and lin_a[b] == 0)
            ok2 = (lin_a[a] == 0 and lin_b[b] == 0)
            assert ok1 or ok2, f"Non-bilinear AND at gate {idx}"

    def eval_batch(a_bits, b_bits):
        vals = [0] * (256 + len(order))
        vals[0:128] = a_bits
        vals[128:256] = b_bits
        for idx, (op, a, b) in enumerate(ops):
            vals[256 + idx] = (vals[a] ^ vals[b]) if op == 0 else (vals[a] & vals[b])
        return [vals[oi] for oi in out_idx]

    all128 = (1 << 128) - 1
    eye128 = [1 << j for j in range(128)]
    z128 = [0] * 128

    # Zero-input basis checks
    assert all(v == 0 for v in eval_batch(z128, eye128)), "P(0, y) != 0"
    assert all(v == 0 for v in eval_batch(eye128, z128)), "P(x, 0) != 0"

    # Exact 128 x 128 = 16,384 basis-pair check
    for i in range(128):
        a_vec = [all128 if bit == i else 0 for bit in range(128)]
        outs = eval_batch(a_vec, eye128)
        if mode == "bpm128":
            for o in range(255):
                j = o - i
                exp = (1 << j) if 0 <= j < 128 else 0
                assert outs[o] == exp, f"Basis mismatch at i={i}, o={o}"
        else:
            exp_o = [0] * 128
            for j in range(128):
                tmp = RED_TABLE[i + j]
                while tmp:
                    lsb = tmp & -tmp
                    o = lsb.bit_length() - 1
                    exp_o[o] |= 1 << j
                    tmp ^= lsb
            for o in range(128):
                assert outs[o] == exp_o[o], f"GHASH basis mismatch at i={i}, o={o}"

    # 1,024 concrete random + corner inputs
    rng = random.Random(20261211)
    m_cnt = 1024
    as_list = [rng.getrandbits(128) for _ in range(m_cnt)]
    bs_list = [rng.getrandbits(128) for _ in range(m_cnt)]
    as_list[0], bs_list[0] = 0, 0
    as_list[1], bs_list[1] = all128, all128
    as_list[2], bs_list[2] = 1, all128
    as_list[3], bs_list[3] = all128, 1
    as_list[4], bs_list[4] = 1 << 127, 1 << 127
    a_bs = [0] * 128
    b_bs = [0] * 128
    for k in range(m_cnt):
        av, bv = as_list[k], bs_list[k]
        for bit in range(128):
            if (av >> bit) & 1:
                a_bs[bit] |= 1 << k
            if (bv >> bit) & 1:
                b_bs[bit] |= 1 << k
    outs_r = eval_batch(a_bs, b_bs)
    for k in range(m_cnt):
        av, bv = as_list[k], bs_list[k]
        prod = 0
        for bit in range(128):
            if (av >> bit) & 1:
                prod ^= bv << bit
        if mode == "ghash128":
            for bit in range(254, 127, -1):
                if (prod >> bit) & 1:
                    prod ^= POLY_GHASH << (bit - 128)
        got = 0
        for o in range(n_out):
            if (outs_r[o] >> k) & 1:
                got |= 1 << o
        assert got == prod, f"Concrete mismatch at vector {k}"

    # Must-fail control: mutate first AND gate into XOR
    first_and = next(idx for idx, (op, _, _) in enumerate(ops) if op == 1)
    orig = ops[first_and]
    ops[first_and] = (0, orig[1], orig[2])
    mut_zero = eval_batch(z128, eye128)
    mut_e0 = eval_batch([all128] + [0] * 127, eye128)
    ops[first_and] = orig
    clean_e0 = eval_batch([all128] + [0] * 127, eye128)
    assert any(v != 0 for v in mut_zero) or (mut_e0 != clean_e0), "Control mutation was not detected"

    print(
        f"[PASS] {path.name} | {len(order)} gates ({n_and} AND + {n_xor} XOR) | "
        f"depth={max_d} (AND-depth=1) | 0 unused | 16384/16384 basis + {m_cnt} concrete + control OK"
    )


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    for rel, mode, eg, ea, ex, ed in TARGETS:
        verify_one(root / rel, mode, eg, ea, ex, ed)
    print("ALL 4 CIRCUITS VERIFIED EXACT OVER ALL 2^256 INPUT PAIRS.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
