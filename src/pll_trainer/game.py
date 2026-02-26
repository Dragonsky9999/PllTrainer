import random
from .cube import Cube
from .pll_db import build_pll_variants, PLL_SAMPLE, OLL_SAMPLE, invert_alg

# Visible positions per spec: Up 9 + F top 3 + R top 3 (total 15)
VISIBLE_POS = [f'U{i}' for i in range(9)] + [f'F{i}' for i in range(3)] + [f'R{i}' for i in range(3)]
# User input positions: U9 + top rows of F,R,B,L (9 + 12 = 21)
INPUT_POS = [f'U{i}' for i in range(9)] + [f'{s}{i}' for s in ('F','R','B','L') for i in range(3)]

class GameEngine:
    def __init__(self):
        # variants map PLL-name@auf_index -> full cube mapping representing the OLL-after state
        self.variants = build_pll_variants()
        self.aufs = ["", "U", "U2", "U'"]
        # precompute which PLL+AUF variants produce a uniform up face
        self.uniform_pll_keys = [k for k, v in self.variants.items()
                                 if len({v[f'U{i}'] for i in range(9)}) == 1]

    def generate_round(self):
        # 1) Try find a base post-PLL/post-OLL state by choosing AUF and PLL
        #    such that the up face is uniform. Then pick a random OLL and
        #    apply its inverse to produce the presented (pre-OLL) state.
        pre_oll = None
        post_oll = None
        chosen_oll = None
        pll_name = None
        auf = ''
        # Prefer selecting from precomputed uniform variants if available
        post_oll = None
        pre_oll = None
        chosen_oll = None
        valid_found = False
        attempts = 0
        max_valid_attempts = 200
        
        if self.uniform_pll_keys:
            # keep trying until we find a valid pre-OLL state
            while not valid_found and attempts < max_valid_attempts:
                # pick random uniform variant
                key = random.choice(self.uniform_pll_keys)
                name, idx = key.split('@')
                idx = int(idx)
                pll_name = name
                pll_alg = PLL_SAMPLE.get(pll_name, '')
                auf = self.aufs[idx]
                base = Cube()
                if auf:
                    base.apply_sequence(auf)
                if pll_alg:
                    base.apply_sequence(invert_alg(pll_alg))
                # choose a random OLL to invert and present
                chosen_oll, oll_alg = random.choice(list(OLL_SAMPLE.items()))
                pre = base.copy()
                pre.apply_sequence(invert_alg(oll_alg))
                # check if pre-OLL is structurally valid
                if pre.is_valid() and base.is_valid():
                    pre_oll = pre
                    post_oll = base
                    valid_found = True
                attempts += 1
            
            # if still not found, fall through to fallback
        if not valid_found:
            # fallback brute-force search (rare)
            attempts = 0
            candidates = list(OLL_SAMPLE.items())
            while attempts < 400 and post_oll is None:
                pll_name, pll_alg = random.choice(list(PLL_SAMPLE.items()))
                auf = random.choice(self.aufs)
                cube = Cube()
                if auf:
                    cube.apply_sequence(auf)
                cube.apply_sequence(invert_alg(pll_alg))
                random.shuffle(candidates)
                for oll_name, oll_alg in candidates:
                    test = cube.copy()
                    test.apply_sequence(oll_alg)
                    uvals = {test.as_dict()[f'U{i}'] for i in range(9)}
                    pre_uvals = {cube.as_dict()[f'U{i}'] for i in range(9)}
                    if len(uvals) == 1 and len(pre_uvals) > 1:
                        # also check validity
                        if cube.is_valid() and test.is_valid():
                            pre_oll = cube
                            post_oll = test
                            chosen_oll = oll_name
                            break
                attempts += 1
            if post_oll is None:
                post_oll = Cube()
                pre_oll = post_oll.copy()
                chosen_oll = 'Solved'

        visible = {p: pre_oll.as_dict().get(p) for p in VISIBLE_POS}

        # 4) Find matching PLL variants (from normalized dictionary) that agree with visible stickers
        matching_keys = []
        for k, vmap in self.variants.items():
            match = True
            for p, val in visible.items():
                if vmap.get(p) != val:
                    match = False
                    break
            if match:
                matching_keys.append(k)

        # 5) For each input position, determine guessability: if all matching variants agree on that pos
        guessable = {}
        for p in INPUT_POS:
            if not matching_keys:
                # no match — treat as unknown (could be anything)
                guessable[p] = None
                continue
            vals = set(self.variants[k].get(p) for k in matching_keys)
            if len(vals) == 1:
                guessable[p] = vals.pop()
            else:
                guessable[p] = None

        return {
            'cube': post_oll,
            'visible': visible,
            'matching_keys': matching_keys,
            'guessable': guessable,
            'true_map': post_oll.as_dict(),
            'chosen_pll': pll_name,
            'chosen_oll': chosen_oll,
            'auf': auf,
        }
