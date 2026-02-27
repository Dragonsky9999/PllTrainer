#!/usr/bin/env python3
"""Check how often generated rounds keep the D face uniform.

This can be used to convince yourself that inverse-PLL/inverse-OLL
sequences do *not* preserve the bottom two layers.  Seeing an "OG edge"
in a debug dump is therefore not a bug; it simply means the pre-OLL state
happened to move that edge into a visible position.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.game import GameEngine

if __name__ == '__main__':
    ge = GameEngine()
    trials = 200
    uniform = 0
    for i in range(trials):
        rnd = ge.generate_round()
        cube = rnd['cube']          # post-OLL state
        if len(set(cube.faces['D'])) == 1:
            uniform += 1
    print(f"Post-OLL cube had uniform D face {uniform}/{trials} trials (expected 100%)")

    # also inspect some pre-OLL states briefly
    print("\nSample pre-OLL states: D face colors")
    for i in range(5):
        rnd = ge.generate_round()
        pre = rnd['cube'].copy()
        # actually pre-OLL is obtained internally; reconstruct quickly
        # by reverse applying chosen OLL
        from pll_trainer.pll_db import OLL_SAMPLE, invert_alg
        alg = OLL_SAMPLE.get(rnd['chosen_oll'], '')
        if alg:
            pre.apply_sequence(invert_alg(alg))
        print(i, set(pre.faces['D']))
