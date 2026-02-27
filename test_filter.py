#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.pll_db import PLL_SAMPLE, OLL_SAMPLE, _has_advanced_moves

print("PLL Count (after filtering):", len(PLL_SAMPLE))
print("OLL Count (after filtering):", len(OLL_SAMPLE))

# Count how many have advanced moves
from pll_trainer.alg_fetcher import load_local
import json

_data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'data'))
_pll_path = os.path.join(_data_dir, 'pll.json')
_oll_path = os.path.join(_data_dir, 'oll.json')

raw_pll = load_local(_pll_path) or {}
raw_oll = load_local(_oll_path) or {}

print(f"\nRaw PLL loaded: {len(raw_pll)}")
print(f"Raw OLL loaded: {len(raw_oll)}")

pll_with_advanced = sum(1 for alg in raw_pll.values() if _has_advanced_moves(alg))
oll_with_advanced = sum(1 for alg in raw_oll.values() if _has_advanced_moves(alg))

print(f"\nPLL with advanced moves: {pll_with_advanced}")
print(f"OLL with advanced moves: {oll_with_advanced}")

print(f"\nPLL kept: {len(PLL_SAMPLE)}/{len(raw_pll)}")
print(f"OLL kept: {len(OLL_SAMPLE)}/{len(raw_oll)}")

# Test if these work
print("\n" + "="*50)
print("Testing filtered OLL/PLL:")

from pll_trainer.cube import Cube
from pll_trainer.pll_db import invert_alg

errors = 0
print("\nChecking bottom-two integrity of loaded PLL/OLL")
origin = Cube().as_dict()
bottom_two = [f'D{i}' for i in range(9)] + [f'{f}{i}' for f in ('F','R','B','L') for i in (3,4,5)]

for name, alg in PLL_SAMPLE.items():
    c = Cube()
    if alg:
        c.apply_sequence(invert_alg(alg))
    d = c.as_dict()
    if any(d[pos] != origin[pos] for pos in bottom_two):
        print(f"⚠ PLL {name} inverse disturbs bottom-two")
        errors += 1

for name, alg in OLL_SAMPLE.items():
    c = Cube()
    if alg:
        c.apply_sequence(invert_alg(alg))
    d = c.as_dict()
    if any(d[pos] != origin[pos] for pos in bottom_two):
        print(f"⚠ OLL {name} inverse disturbs bottom-two")
        errors += 1

if errors == 0:
    print("✓ All loaded algorithms preserve bottom-two when reversed")

# verify that all remaining PLLs behave like PLLs (uniform up face on
# inverse sequence)
errors2 = 0
for name, alg in PLL_SAMPLE.items():
    c = Cube()
    if alg:
        c.apply_sequence(invert_alg(alg))
    uvals = {c.as_dict()[f'U{i}'] for i in range(9)}
    if len(uvals) != 1:
        print(f"⚠ PLL {name} inverse does not produce a uniform up face")
        errors2 += 1
if errors2 == 0:
    print("✓ All filtered PLLs have inverses that keep one color on the U face")

# generation consistency: run several rounds and ensure chosen_oll actually maps
from pll_trainer.game import GameEngine, _cube_bottom_two_solved
engine = GameEngine()
for i in range(50):
    rnd = engine.generate_round()
    post = rnd['cube']
    chosen = rnd['chosen_oll']
    oll_alg = OLL_SAMPLE.get(chosen, '')
    # reconstruct the pre-OLL state by undoing the OLL on the post state
    pre = post.copy()
    pre.apply_sequence(invert_alg(oll_alg))
    pre.normalize_orientation()
    # basic bottom-two sanity
    if not (_cube_bottom_two_solved(pre) and _cube_bottom_two_solved(post)):
        print(f"⚠ bottom-two check failed on round {i} alg {chosen}")
        errors2 += 1
    # applying the OLL again should yield the original post state
    test = pre.copy()
    test.apply_sequence(oll_alg)
    test.normalize_orientation()
    if test.as_dict() != post.as_dict():
        print(f"⚠ generation consistency error on round {i} alg {chosen}")
        errors2 += 1
if errors2 == 0:
    print("✓ generation consistency check passed for sampled rounds")
