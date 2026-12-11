#!/usr/bin/env python3
"""
Side-by-side check of these circuits against the previous best published
circuits for the same fields (gf2m-circuits, October 2026), with the same rules.

Usage:
    git clone https://github.com/Swapnil-jain/gf2m-circuits
    python3 compare.py gf2m-circuits

Both circuit formats are parsed ('^'/'&' here, '+'/'x' in gf2m-circuits).
Every circuit is checked exhaustively over all 2^(2m) input pairs (bit-sliced),
then gate count, AND count, gate depth and AND depth are printed, followed by
the fewest gates at each depth bound for each field.
Python 3 standard library only.
"""

import os
import re
import sys

FIELDS = [
    # (name, m, polynomial, our files, earlier files inside gf2m-circuits/multipliers)
    ("GF(2^8) AES", 8, 0x11B,
     ["gf256_aes_112_d6", "gf256_aes_109_d7", "gf256_aes_108_d8", "gf256_aes_107_d9"],
     ["circuits/aes%s.slp" % s for s in
      ("107_d13", "107_k35", "107_k36", "108_d12", "108_d19", "109_d18", "110_d20",
       "110_d7", "112_d14", "112_d6", "113_d15", "114_d9", "115_cmtprods_d15")]),
    ("GF(2^9)", 9, 0x211, ["gf512_940_140_d6"],
     ["contrib/circuits/f9_d6.slp", "contrib/circuits/f9_d7.slp"]),
    ("GF(2^10)", 10, 0x409, ["gf1024_1030_169_d7", "gf1024_0x409_165_d8", "gf1024_1030_167_d8", "gf1024_1030_165_d9"],
     ["contrib/circuits/f10_d8.slp"]),
    ("GF(2^11)", 11, 0x805, ["gf2048_1120_198_d8", "gf2048_1120_197_d9"],
     ["contrib/circuits/f11_d8.slp"]),
    ("GF(2^12)", 12, 0x1009, ["gf4096_1230_207_d7"],
     ["circuits/final_f12.slp"]),
]

GATE = re.compile(r"(\w+)\s*=\s*(\w+)\s*([&^+x])\s*(\w+)$")
WIRE = re.compile(r"(\w+)\s*=\s*(\w+)$")


def check(path, m, poly):
    gates, outs = [], {}
    for raw in open(path, encoding="utf-8"):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        g = GATE.match(line)
        if g:
            d, x, op, y = g.groups()
            gates.append((d.lower(), x.lower(), op in "&x", y.lower()))
            continue
        w = WIRE.match(line)
        if not w:
            raise ValueError("%s: cannot parse %r" % (path, line))
        outs[w.group(1).lower()] = w.group(2).lower()
    n = 1 << m
    full = (1 << n) - 1
    bvec = [sum(1 << b for b in range(n) if b >> j & 1) for j in range(m)]
    depth, adepth = {}, {}
    defined = {"a%d" % i for i in range(m)} | {"b%d" % i for i in range(m)}
    for d, x, is_and, y in gates:
        if x not in defined or y not in defined or d in defined:
            raise ValueError("%s: invalid gate %s" % (path, d))
        defined.add(d)
        depth[d] = 1 + max(depth.get(x, 0), depth.get(y, 0))
        adepth[d] = is_and + max(adepth.get(x, 0), adepth.get(y, 0))
    out = [outs["c%d" % i] for i in range(m)]
    ok = True
    for a in range(n):
        val = {"a%d" % i: (full if a >> i & 1 else 0) for i in range(m)}
        for j in range(m):
            val["b%d" % j] = bvec[j]
        for d, x, is_and, y in gates:
            val[d] = (val[x] & val[y]) if is_and else (val[x] ^ val[y])
        # reference: a*b = sum over j of b_j * (a * x^j mod p)
        want, t = [0] * m, a
        for j in range(m):
            for i in range(m):
                if t >> i & 1:
                    want[i] ^= bvec[j]
            t <<= 1
            if t >> m & 1:
                t ^= poly
        if [val[o] for o in out] != want:
            ok = False
            break
    n_and = sum(1 for g in gates if g[2])
    return ok, len(gates), n_and, max(depth[o] for o in out), max(adepth[o] for o in out)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    theirs_root = os.path.join(sys.argv[1], "multipliers")
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "circuits")
    for name, m, poly, ours, theirs in FIELDS:
        print("\n%s, polynomial %#x" % (name, poly))
        print("  %-30s %-7s %5s %4s %4s %6s %8s" % ("circuit", "source", "gates", "AND", "XOR", "depth", "AND-dep"))
        rows = []
        for src, paths in (("ours", [os.path.join(here, f + ".slp") for f in ours]),
                           ("earlier", [os.path.join(theirs_root, f) for f in theirs])):
            for p in paths:
                ok, g, a, d, ad = check(p, m, poly)
                rows.append((src, g, d))
                print("  %-30s %-7s %5d %4d %4d %6d %8d  %s" % (
                    os.path.basename(p), src, g, a, g - a, d, ad, "correct" if ok else "WRONG"))
        lo = min(d for _, _, d in rows)
        hi = max(d for _, _, d in rows)
        print("  fewest gates per depth bound:")
        for bound in range(lo, hi + 1):
            best = {}
            for src, g, d in rows:
                if d <= bound and g < best.get(src, 1 << 30):
                    best[src] = g
            print("    depth <= %2d:  ours %s   earlier %s" % (
                bound, best.get("ours", "-"), best.get("earlier", "-")))


if __name__ == "__main__":
    main()
