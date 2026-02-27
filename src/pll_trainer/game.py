import random
from .cube import Cube
from .pll_db import build_pll_variants, PLL_SAMPLE, OLL_SAMPLE, invert_alg

# helper used in generation to verify that a cube state has its bottom two
# layers solved (up to rotation).  We normalize orientation to ignore global
# rotations and then compare multisets of stickers on the D face and the row
# immediately above it on the four side faces.
def _cube_bottom_two_solved(cube: Cube) -> bool:
    origin = Cube()
    origin.normalize_orientation()
    c2 = cube.copy()
    c2.normalize_orientation()
    bottom_two = [f'D{i}' for i in range(9)] + [f'{f}{i}' for f in ('F','R','B','L') for i in (6,7,8)]
    orig_colors = sorted(origin.as_dict()[p] for p in bottom_two)
    out_colors = sorted(c2.as_dict()[p] for p in bottom_two)
    return orig_colors == out_colors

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
        # track how often each OLL has been used; helps rebalance selection
        self.oll_counts = {name: 0 for name in OLL_SAMPLE}
        # maintain a queue for round-robin selection to equalize frequency
        self.oll_queue = []
        self._refresh_oll_queue()

    def _refresh_oll_queue(self):
        """Refill and shuffle the OLL queue for round-robin selection."""
        self.oll_queue = list(OLL_SAMPLE.keys())
        random.shuffle(self.oll_queue)

    def generate_round(self):
        # 1) Try find a base post-PLL/post-OLL state by choosing AUF and PLL
        #    such that the up face is uniform. Then pick an OLL (via round-robin
        #    to balance frequency) and apply its inverse to produce the presented
        #    (pre-OLL) state.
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
            # choose OLL first to ensure fair distribution
            # choose OLL from queue
            while not valid_found and attempts < max_valid_attempts:
                if not self.oll_queue:
                    self._refresh_oll_queue()
                chosen_oll = self.oll_queue.pop()
                oll_alg = OLL_SAMPLE.get(chosen_oll, '')
                # now try some random bases to satisfy this OLL
                # we only increment attempts for each base trial to bound total work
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
                # orientation may have been changed by rotations in the PLL
                base.normalize_orientation()

                pre = base.copy()
                pre.apply_sequence(invert_alg(oll_alg))
                pre.normalize_orientation()
                if pre.is_valid() and base.is_valid():
                    # ensure both pre/post cubes still have bottom-two solved; if
                    # an algorithm disturbs them we don't want it to be presented.
                    if not (_cube_bottom_two_solved(pre) and _cube_bottom_two_solved(base)):
                        attempts += 1
                        continue
                    # verify that applying the OLL alg to the generated pre-state
                    # actually returns us to the base (uniform up) configuration.
                    check = pre.copy()
                    check.apply_sequence(oll_alg)
                    check.normalize_orientation()
                    if check.as_dict() != base.as_dict():
                        # algorithm does not behave consistently; skip it
                        attempts += 1
                        continue
                    pre_oll = pre
                    post_oll = base
                    valid_found = True
                    # record usage
                    self.oll_counts[chosen_oll] = self.oll_counts.get(chosen_oll, 0) + 1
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
                cube.normalize_orientation()
                random.shuffle(candidates)
                for oll_name, oll_alg in candidates:
                    test = cube.copy()
                    test.apply_sequence(oll_alg)
                    uvals = {test.as_dict()[f'U{i}'] for i in range(9)}
                    pre_uvals = {cube.as_dict()[f'U{i}'] for i in range(9)}
                    if len(uvals) == 1 and len(pre_uvals) > 1:
                        # also check validity and bottom-two preservation
                        if (cube.is_valid() and test.is_valid() and
                                _cube_bottom_two_solved(cube) and
                                _cube_bottom_two_solved(test)):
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

    def find_round_for_oll(self, oll_name: str, max_attempts: int = 1) -> dict | None:
        """Try to construct a valid round for a given OLL.

        Unlike ``generate_round`` (which picks a random OLL and random PLL/AUF
        combos until one works), this helper exhaustively searches the precomputed
        uniform-PLL variants for the *specific* ``oll_name``.  It returns the same
        dictionary structure as ``generate_round`` if successful, or ``None`` if
        no valid combination exists.

        The search is deterministic and therefore suitable for unit tests or
        reachability analysis; callers can call it once per OLL instead of
        sampling hundreds of random rounds.
        """
        oll_alg = OLL_SAMPLE.get(oll_name, '')
        if oll_alg == "":
            return None

        # first go through the uniform_pll_keys since those produce a uniform up
        # face by construction.  This mirrors the first branch of
        # ``generate_round`` but targeted at a single OLL.
        for key in self.uniform_pll_keys:
            name, idx = key.split('@')
            idx = int(idx)
            pll_alg = PLL_SAMPLE.get(name, '')
            auf = self.aufs[idx]
            base = Cube()
            if auf:
                base.apply_sequence(auf)
            if pll_alg:
                base.apply_sequence(invert_alg(pll_alg))
            base.normalize_orientation()

            pre = base.copy()
            pre.apply_sequence(invert_alg(oll_alg))
            pre.normalize_orientation()
            if (pre.is_valid() and base.is_valid() and
                    _cube_bottom_two_solved(pre) and
                    _cube_bottom_two_solved(base)):
                # verify algorithm behaves consistently
                check = pre.copy()
                check.apply_sequence(oll_alg)
                check.normalize_orientation()
                if check.as_dict() == base.as_dict():
                    return {
                        'cube': base,
                        'chosen_oll': oll_name,
                        'chosen_pll': name,
                        'auf': auf,
                    }

        # fallback to brute-force same as generate_round's second branch; this
        # is unlikely needed for tests but keeps semantics identical.
        candidates = list(OLL_SAMPLE.items())
        attempts = 0
        while attempts < max_attempts:
            for pll_name, pll_alg in PLL_SAMPLE.items():
                for auf in self.aufs:
                    cube = Cube()
                    if auf:
                        cube.apply_sequence(auf)
                    cube.apply_sequence(invert_alg(pll_alg))
                    cube.normalize_orientation()
                    test = cube.copy()
                    test.apply_sequence(oll_alg)
                    uvals = {test.as_dict()[f'U{i}'] for i in range(9)}
                    pre_uvals = {cube.as_dict()[f'U{i}'] for i in range(9)}
                    if len(uvals) == 1 and len(pre_uvals) > 1:
                        if (cube.is_valid() and test.is_valid() and
                                _cube_bottom_two_solved(cube) and
                                _cube_bottom_two_solved(test)):
                            check = cube.copy()
                            check.apply_sequence(oll_alg)
                            check.normalize_orientation()
                            if check.as_dict() == test.as_dict():
                                return {
                                    'cube': test,
                                    'chosen_oll': oll_name,
                                    'chosen_pll': pll_name,
                                    'auf': auf,
                                }
            attempts += 1
        return None
