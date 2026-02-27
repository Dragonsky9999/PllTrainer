#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.pll_db import ALL_OLL_SAMPLE
from pll_trainer.game import GameEngine
from collections import Counter

# Check normalization status
print("OLL after normalization:")
prefixes = Counter()
for name, alg in ALL_OLL_SAMPLE.items():
    if alg:
        first = alg.split()[0]
        prefixes[first] += 1

# print counts and verify
rot_tokens = ['y', "y'", 'y2', 'x', "x'", 'x2', 'z', "z'", 'z2']
for token in sorted(prefixes.keys()):
    if token in rot_tokens:
        print(f"  Rotation {token}: {prefixes[token]}")
    elif token == '':
        # prefix == '' means alg was empty
        print(f"  Empty algs: {prefixes[token]}")
    else:
        print(f"  {token}: {prefixes[token]}")

rot_total = sum(prefixes[t] for t in rot_tokens)
assert rot_total == 0, f"Found {rot_total} algorithms still starting with a rotation"

# deterministically attempt each OLL once
engine = GameEngine()
oll_use = Counter()
unreachable = []
for name in ALL_OLL_SAMPLE:
    if engine.find_round_for_oll(name) is None:
        unreachable.append(name)
    else:
        oll_use[name] += 1

print(f"\nOLLs reachable: {len(oll_use)}/{len(ALL_OLL_SAMPLE)}")
if unreachable:
    print(f"Unreachable ({len(unreachable)}): {', '.join(unreachable)}")
