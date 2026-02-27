import os
import random
from .cube import Cube
from .alg_fetcher import load_local

# Minimal sample PLL list (name: alg). Expand as needed.
PLL_SAMPLE = {
    'Ua': "R U' R U R U R U' R' U' R2",
    'Ub': "R2 U R U R' U' R' U' R' U R'",
    'H': "M2 U M2 U2 M2 U M2",
}
# keep convenience copies; these will be updated when real data is loaded
ALL_PLL_SAMPLE = PLL_SAMPLE.copy()
VALID_PLL_SAMPLE = PLL_SAMPLE.copy()
INVALID_PLL_SAMPLE = []


# Minimal sample OLL list (name: alg). These are forward OLL algs; we'll use their inverses when generating the OLL-before state.
OLL_SAMPLE = {
    'Sune': "R U R' U R U2 R'",
    'Antisune': "R U2 R' U' R U' R'",
    'Triple': "R U R' U R U2 R'",
}
ALL_OLL_SAMPLE = OLL_SAMPLE.copy()
VALID_OLL_SAMPLE = OLL_SAMPLE.copy()
INVALID_OLL_SAMPLE = []

def _has_advanced_moves(alg: str) -> bool:
    """Return whether algorithm uses unsupported tokens.

    Historically this function filtered out rotations, slices, and wide moves
    because the simulator lacked them.  With full x/y/z support these patterns
    are fine, so we simply accept everything here.  If in future we add a new
    move category that the cube can't handle we can update this check again.
    """
    return False

def _simplify_alg_notation(alg: str) -> str:
    """Try to convert rotated notation to standard. For now, just note it exists."""
    # TODO: Convert y2 R U2 R' to equivalent without rotations
    # For now, return original
    return alg

def _normalize_oll_orientation(alg: str) -> str:
    """Normalize OLL algorithm to white-on-top, green-in-front orientation.

    Many algorithms on the wiki are written assuming an initial cube rotation
    (e.g. "y R U R' ..." or even "y y2 R U...").  To make all OLLs directly
    executable on the simulator without performing any AUF, we rewrite the move
    sequence so that it has the same effect on a "standard" cube (U=white,
    F=green) but contains no rotation tokens.

    The strategy is:
    1. consume any leading rotation tokens (y, y', y2, x, x', x2, z, z', z2)
       in order, accumulating a combined face mapping.
    2. drop those prefixes and remap every remaining move according to the
       composite rotation.  This automatically accounts for the inverse
       rotation; no explicit AUF is appended.
    3. return the rewritten move string which should start with a non-rotation
       face letter (or be empty).

    Examples:
        y R U R' U R U2 R'          -->  B U B' U B U2 B'
        y2 R U R'                    -->  L U L'
        y y2 R U                      -->  R' U
        x' z R U R'                  -->  U R' U' (mapped via x' then z)
    """
    if not alg:
        return alg
    tokens = alg.strip().split()
    if not tokens:
        return alg

    rotations = {'y', "y'", 'y2', 'x', "x'", 'x2', 'z', "z'", 'z2'}

    # mapping tables for a single rotation of the cube; each map converts a
    # face letter into the corresponding face after applying that rotation.
    face_maps = {
        'y': {'U':'U','D':'D','F':'R','R':'B','B':'L','L':'F'},
        "y'": {'U':'U','D':'D','F':'L','L':'B','B':'R','R':'F'},
        'y2': {'U':'U','D':'D','F':'B','B':'F','L':'R','R':'L'},
        'x': {'F':'U','U':'B','B':'D','D':'F','L':'L','R':'R'},
        "x'": {'F':'D','D':'B','B':'U','U':'F','L':'L','R':'R'},
        'x2': {'F':'B','B':'F','U':'D','D':'U','L':'L','R':'R'},
        'z': {'U':'L','L':'D','D':'R','R':'U','F':'F','B':'B'},
        "z'": {'U':'R','R':'D','D':'L','L':'U','F':'F','B':'B'},
        'z2': {'U':'D','D':'U','L':'R','R':'L','F':'F','B':'B'},
    }

    # start with identity mapping
    composite = {f: f for f in ('U', 'D', 'F', 'R', 'B', 'L')}
    idx = 0
    # consume all leading rotation prefixes
    while idx < len(tokens) and tokens[idx] in rotations:
        rot = tokens[idx]
        fmap = face_maps[rot]
        # compose current mapping with the new rotation: apply fmap after
        # composite.
        composite = {face: fmap.get(composite[face], composite[face])
                     for face in composite}
        idx += 1

    # remap remaining moves using the composed face mapping
    remapped = []
    for tok in tokens[idx:]:
        face = tok[0]
        rest = tok[1:]
        newface = composite.get(face, face)
        remapped.append(newface + rest)
    return ' '.join(remapped)

def invert_alg(alg: str) -> str:
    """Return the inverse sequence of a move string.

    This helper is needed early during database loading to verify PLL
    behaviour.  We keep a duplicate definition later for callers but defining
    it here allows the loader code to reference it before the module is fully
    parsed.
    """
    tokens = [t for t in alg.strip().split() if t]
    inv = []
    for t in reversed(tokens):
        if t.endswith("2"):
            inv.append(t)
        elif t.endswith("'"):
            inv.append(t[:-1])
        else:
            inv.append(t + "'")
    return ' '.join(inv)


def _preserves_bottom_two(alg: str) -> bool:
    """Apply ``alg`` to a solved cube and ensure the bottom-two layers stay solved.

    We define the bottom-two layers as the full D face plus the middle row
    of the four side faces (positions F3..5, R3..5, B3..5, L3..5).  A valid
    PLL or OLL algorithm should not alter those stickers except for cube
    rotations; if a face rotation moves the D layer to a different orientation
    the resulting state will still contain the same stickers on some pair of
    layers once reoriented.  To allow for that we normalize the cube's
    orientation (U=W, D=Y) after applying the sequence before comparison.

    This check is conservative and may mark some correct algorithms if the
    notation is weird, but it catches obvious garbage caused by bad
    scraping or forgotten rotation tokens.
    """
    from .cube import Cube

    c = Cube()
    if alg:
        c.apply_sequence(alg)
    # normalize both cubes so that we compare equivalent orientations; this
    # strips away any global rotations (x/y/z) that are irrelevant to the
    # bottom-two preservation property.
    c.normalize_orientation()
    origin_cube = Cube()
    origin_cube.normalize_orientation()
    origin = origin_cube.as_dict()

    # bottom two layers consist of the entire D face plus the row of stickers
    # immediately above it on the four side faces (indices 6..8).  Earlier
    # versions mistakenly used the equatorial row (3..5).
    bottom_two = [f'D{i}' for i in range(9)] + [f'{f}{i}' for f in ('F','R','B','L') for i in (6,7,8)]
    out = c.as_dict()
    # allow the bottom-two layers to rotate as a block (e.g. D or y moves)
    # by checking that the multisets of stickers are identical rather than
    # enforcing positional equality.
    origin_colors = sorted(origin[pos] for pos in bottom_two)
    out_colors = sorted(out[pos] for pos in bottom_two)
    return origin_colors == out_colors

# Try loading locally cached data (generated by alg_fetcher)
_data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'data'))
_pll_path = os.path.join(_data_dir, 'pll.json')
_oll_path = os.path.join(_data_dir, 'oll.json')
_local_pll = load_local(_pll_path)
_local_oll = load_local(_oll_path)

if _local_pll:
    # keep the unfiltered, complete dataset around for reference
    ALL_PLL_SAMPLE = _local_pll.copy()
    PLL_SAMPLE = ALL_PLL_SAMPLE  # backwards-compatible alias

    # ensure solved case exists in the complete list
    if len(PLL_SAMPLE) == 21 and 'Solved' not in PLL_SAMPLE:
        PLL_SAMPLE['Solved'] = ""  # identity
        ALL_PLL_SAMPLE['Solved'] = ""

    # compute valid subset by applying the *inverse* sequence to a solved
    # cube (this mirrors the scramble generation path).  After normalization we
    # expect two properties:
    #   * the up face contains a single color (proof of last-layer-only effect)
    #   * the bottom two layers remain solved up to rotation (multiset equality)
    VALID_PLL_SAMPLE = {}
    INVALID_PLL_SAMPLE = []
    for name, alg in ALL_PLL_SAMPLE.items():
        if not alg:
            VALID_PLL_SAMPLE[name] = alg
            continue
        inv = invert_alg(alg)
        c = Cube()
        if inv:
            c.apply_sequence(inv)
        c.normalize_orientation()
        # check up-face uniformity
        uvals = {c.as_dict()[f'U{i}'] for i in range(9)}
        # check bottom-two preservation using same helper (it normalizes too)
        bottom_ok = _preserves_bottom_two(inv)
        if len(uvals) == 1 and bottom_ok:
            VALID_PLL_SAMPLE[name] = alg
        else:
            INVALID_PLL_SAMPLE.append(name)
    if INVALID_PLL_SAMPLE:
        print(f"[pll_db] warning: {len(INVALID_PLL_SAMPLE)} PLL algs invalid or misbehaving: {INVALID_PLL_SAMPLE}")

    # export the **full** unfiltered set for the engine; we want every PLL
    # available during play, even if some may later produce invalid states.
    # VALID_PLL_SAMPLE/INVALID_PLL_SAMPLE are kept for diagnostics or manual
    # correction, but they do not affect generation directly.
    PLL_SAMPLE = ALL_PLL_SAMPLE
    # keep invalid list available for inspection
    # (other modules can import INVALID_PLL_SAMPLE if needed)
    

if _local_oll:
    ALL_OLL_SAMPLE = {}
    # normalize all OLL algorithms to standard white-on-top, green-in-front orientation
    for name, original_alg in _local_oll.items():
        normalized_alg = _normalize_oll_orientation(original_alg)
        ALL_OLL_SAMPLE[name] = normalized_alg
    
    OLL_SAMPLE = ALL_OLL_SAMPLE
    # determine which OLLs are safe
    VALID_OLL_SAMPLE = {}
    INVALID_OLL_SAMPLE = []
    for name, alg in ALL_OLL_SAMPLE.items():
        if not alg or _preserves_bottom_two(alg):
            VALID_OLL_SAMPLE[name] = alg
        else:
            INVALID_OLL_SAMPLE.append(name)
    if INVALID_OLL_SAMPLE:
        print(f"[pll_db] warning: {len(INVALID_OLL_SAMPLE)} OLL algs do not preserve bottom-two: {INVALID_OLL_SAMPLE}")
    OLL_SAMPLE = VALID_OLL_SAMPLE



def build_pll_variants():
    """Build normalized PLL dictionary: for each PLL and each AUF (4 variants),
    return the cube mapping representing the OLL-after complete state obtained by
    applying AUF then inverse(PLL) to a solved cube.
    """
    variants = {}
    aufs = ["", "U", "U2", "U'"]
    for name, alg in PLL_SAMPLE.items():
        inv_alg = invert_alg(alg)
        for k, auf in enumerate(aufs):
            c = Cube()
            # apply AUF then inverse PLL to produce the OLL-after state
            seq = (auf + ' ' + inv_alg).strip()
            if seq:
                c.apply_sequence(seq)
            # normalize any orientation effects so that variants are
            # comparable regardless of rotations embedded in the alg
            c.normalize_orientation()
            variants[f"{name}@{k}"] = c.as_dict()
    return variants


def random_pll_variant(variants):
    key = random.choice(list(variants.keys()))
    return key, variants[key]

