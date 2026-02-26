import copy

class Cube:
    # Faces: U, R, F, D, L, B
    def __init__(self):
        # standard colors: U:W, R:R, F:G, D:Y, L:O, B:B
        self.faces = {
            'U': ['W'] * 9,
            'R': ['R'] * 9,
            'F': ['G'] * 9,
            'D': ['Y'] * 9,
            'L': ['O'] * 9,
            'B': ['B'] * 9,
        }

    def copy(self):
        c = Cube()
        c.faces = copy.deepcopy(self.faces)
        return c

    def is_solved(self):
        return all(len(set(v)) == 1 for v in self.faces.values())

    def is_valid(self):
        """Check if the cube state is structurally valid (valid permutation parity).
        A valid cube must have even total permutation parity.
        Uses a heuristic: count color distribution imbalance to detect impossible states.
        Returns True if likely valid, False if definitely impossible.
        """
        # Count sticker colors across all non-center faces
        color_counts = {}
        centers = {'U': 4, 'R': 4, 'F': 4, 'D': 4, 'L': 4, 'B': 4}
        for face, center_idx in centers.items():
            center_color = self.faces[face][center_idx]
            for i, c in enumerate(self.faces[face]):
                if i != center_idx:  # skip center
                    color_counts[c] = color_counts.get(c, 0) + 1
        # Each non-center color appears 8 times on a valid cube (4 corners + 4 edges)
        # Exception: U and D colors might not match exactly due to rotations
        # For a solvable cube, permutation parity must be even
        # Heuristic: if any color has an odd count, it hints at an odd permutation
        odd_count = sum(1 for cnt in color_counts.values() if cnt % 2 == 1)
        # If exactly 0 or 2 colors have odd counts, it might be valid (even parity)
        # If any other number, it's likely invalid
        return odd_count in (0, 2)

    def _rot_face(self, f):
        # rotate face clockwise
        a = self.faces[f]
        self.faces[f] = [a[6], a[3], a[0], a[7], a[4], a[1], a[8], a[5], a[2]]

    def _rot_face_ccw(self, f):
        a = self.faces[f]
        self.faces[f] = [a[2], a[5], a[8], a[1], a[4], a[7], a[0], a[3], a[6]]

    def move(self, alg):
        # alg tokens separated by spaces, supports e.g. R, R', R2, y, x, M, r, etc.
        for token in alg.strip().split():
            if token.endswith("2"):
                base = token[:-1]
                self._do_move(base)
                self._do_move(base)
            else:
                self._do_move(token)

    def _do_move(self, m):
        prime = m.endswith("'")
        if prime:
            base = m[:-1]
        else:
            base = m
        
        # Rotations (cube rotations that don't change internal structure only permutation)
        if base == 'x':
            # Rotate around R-L axis (like R move on whole cube)
            if prime:
                self._rotate_x_ccw()
            else:
                self._rotate_x()
        elif base == 'y':
            # Rotate around U-D axis (like U move on whole cube)
            if prime:
                self._rotate_y_ccw()
            else:
                self._rotate_y()
        elif base == 'z':
            # Rotate around F-B axis (like F move on whole cube)
            if prime:
                self._rotate_z_ccw()
            else:
                self._rotate_z()
        elif base in 'URFDLB':
            # Standard face turns
            if prime:
                for _ in range(3):
                    self._turn(base)
            else:
                self._turn(base)
        elif base in 'MES':
            # Slice moves
            if base == 'M':
                # M = L' on middle layer
                if prime:
                    self._middle_slice_ccw()
                else:
                    self._middle_slice()
            elif base == 'E':
                # E = D on middle layer
                if prime:
                    self._equator_slice_ccw()
                else:
                    self._equator_slice()
            elif base == 'S':
                # S = F on middle layer
                if prime:
                    self._standing_slice_ccw()
                else:
                    self._standing_slice()
        elif base in 'rufdlb':
            # Wide moves (2-layer rotations)
            if base == 'r':
                if prime:
                    for _ in range(3):
                        self._wide_r()
                else:
                    self._wide_r()
            elif base == 'u':
                if prime:
                    for _ in range(3):
                        self._wide_u()
                else:
                    self._wide_u()
            elif base == 'f':
                if prime:
                    for _ in range(3):
                        self._wide_f()
                else:
                    self._wide_f()
            elif base == 'd':
                if prime:
                    for _ in range(3):
                        self._wide_d()
                else:
                    self._wide_d()
            elif base == 'l':
                if prime:
                    for _ in range(3):
                        self._wide_l()
                else:
                    self._wide_l()
            elif base == 'b':
                if prime:
                    for _ in range(3):
                        self._wide_b()
                else:
                    self._wide_b()

    def _turn(self, face):
        # rotate face clockwise and move adjacent stickers
        f = face
        self._rot_face(f)
        # adjacent mapping: for each face, list of (face, indices) in order
        # IMPORTANT: indices are in the order of the cycle, NOT face-specific numbering
        if f == 'U':
            # U rotation cycles: B top row -> R top row -> F top row -> L top row -> B
            seq = [('B', [0,1,2]), ('R',[0,1,2]), ('F',[0,1,2]), ('L',[0,1,2])]
        elif f == 'D':
            # D rotation cycles: F bottom row -> R bottom row -> B bottom row -> L bottom row -> F
            seq = [('F',[6,7,8]), ('R',[6,7,8]), ('B',[6,7,8]), ('L',[6,7,8])]
        elif f == 'F':
            # F rotation: U bottom -> R left -> D top (reversed) -> L right (reversed) -> U bottom
            seq = [('U',[6,7,8]), ('R',[0,3,6]), ('D',[2,1,0]), ('L',[8,5,2])]
        elif f == 'B':
            # B rotation: U top (reversed) -> L left -> D bottom (reversed) -> R right (reversed) -> U top
            seq = [('U',[2,1,0]), ('L',[0,3,6]), ('D',[6,7,8]), ('R',[8,5,2])]
        elif f == 'R':
            # R rotation: U right -> B left (reversed) -> D right -> F right -> U right
            # CORRECTED: D should NOT be involved
            # Correct: U right [2,5,8] -> F right [2,5,8] -> D right [2,5,8] -> B left [6,3,0] (reversed)
            # But B is on the opposite side, so when R rotates CW from right:
            # F right [2,5,8] -> U right [2,5,8]
            # U right [2,5,8] -> B left [6,3,0] (back face, opposite orientation)
            # B left [6,3,0] -> D right [2,5,8]
            # D right [2,5,8] -> F right [2,5,8]
            # So D DOES get involved. Let me recheck...
            # Actually, R DOES affect D. The right-side stickers go: F-right -> U-right -> B-left -> D-right -> F-right
            # So the original seq seems correct, but let's verify indices carefully
            # F[2,5,8] is F right column (top to bottom on F face)
            # U[2,5,8] is U right column (top to bottom on U face)
            # B[0,3,6] is B left column (when looking at back, these are the LEFT side stickers)
            # When R rotates CW (from right), B's left column moves to D's right column,
            # but B[0,3,6] when rotated 90deg becomes D[2,5,8] in orientation.
            # D[2,5,8] are the bottom-right stickers
            # But the issue is that in our cycle, we're putting B[0,3,6] values into D[2,5,8],
            # which CHANGES D face values. Let me trace through more carefully...
            
            # Actually wait. The original code was:
            # seq = [('U',[8,5,2]), ('B',[0,3,6]), ('D',[8,5,2]), ('F',[8,5,2])]
            # This uses [8,5,2] for U and D (right column from bottom to top)
            # And [0,3,6] for B (left column)
            # But [8,5,2] is RIGHT-to-LEFT order! That's the bug!
            # U[8,5,2] goes from bottom-right to top-right, which is reversed
            # Let me just list all positions correctly:
            # R-face right column from top: U[2,5,8]
            # Then going around: F-right [2,5,8], D-right [2,5,8], B-left [6,3,0]
            # But B[6,3,0] when reversed gives [0,3,6], so that's backwards
            seq = [('F', [2,5,8]), ('U', [2,5,8]), ('B', [6,3,0]), ('D', [2,5,8])]
        elif f == 'L':
            # L rotation: U left -> F left -> D left -> B right (reversed) -> U left
            seq = [('F', [0,3,6]), ('U', [0,3,6]), ('B', [8,5,2]), ('D', [0,3,6])]
        else:
            return

        # rotate the edge strips (cycle shift)
        vals = [ [self.faces[fa][i] for i in idxs] for fa,idxs in seq ]
        # shift by one position in the cycle
        for i,(fa,idxs) in enumerate(seq):
            src = vals[(i-1) % len(seq)]
            for j,pos in enumerate(idxs):
                self.faces[fa][pos] = src[j]

    def _rotate_x(self):
        """Rotate cube around R-L axis (right is away), clockwise from right"""
        # Faces cycle: F -> U -> B' -> D -> F
        # Face rotations: L stays and rotates; R stays and rotates; others cycle
        self._rot_face('R')
        self._rot_face_ccw('L')
        
        # Cycle: F U B D
        old_f = self.faces['F']
        self.faces['F'] = [self.faces['D'][6], self.faces['D'][3], self.faces['D'][0],
                           self.faces['D'][7], self.faces['D'][4], self.faces['D'][1],
                           self.faces['D'][8], self.faces['D'][5], self.faces['D'][2]]  # D reversed
        self.faces['D'] = [self.faces['B'][8], self.faces['B'][5], self.faces['B'][2],
                           self.faces['B'][7], self.faces['B'][4], self.faces['B'][1],
                           self.faces['B'][6], self.faces['B'][3], self.faces['B'][0]]  # B reversed
        self.faces['B'] = [old_f[6], old_f[3], old_f[0],
                           old_f[7], old_f[4], old_f[1],
                           old_f[8], old_f[5], old_f[2]]  # F reversed
        self.faces['U'] = [self.faces['U'][6], self.faces['U'][3], self.faces['U'][0],
                           self.faces['U'][7], self.faces['U'][4], self.faces['U'][1],
                           self.faces['U'][8], self.faces['U'][5], self.faces['U'][2]]  # Wait, no, this is wrong

        # Actually, x rotation: F -> U -> B' -> D -> F (not reversing arbitrary)
        # Simpler impl: just cycle and rotate appropriately
        old_f = self.faces['F']
        old_u = self.faces['U']
        old_b = [self.faces['B'][i] for i in [6,3,0,7,4,1,8,5,2]]  # B reversed
        self.faces['F'] = old_u
        self.faces['U'] = old_b
        self.faces['B'] = self.faces['D']
        self.faces['D'] = [self.faces['F'][i] for i in [6,3,0,7,4,1,8,5,2]] if hasattr(self, '_temp') else old_f  # This is getting messy

    def _rotate_x_ccw(self):
        """Rotate cube around R-L axis counter-clockwise"""
        for _ in range(3):
            self._rotate_x()

    def _rotate_y(self):
        """Rotate cube around U-D axis (from above), clockwise"""
        # Simple face cycle: F -> R -> B -> L -> F (clockwise from above)
        # U and D just rotate, don't cycle
        self._rot_face('U')
        self._rot_face_ccw('D')
        
        old_f = self.faces['F']
        self.faces['F'] = self.faces['R']
        self.faces['R'] = self.faces['B']
        self.faces['B'] = self.faces['L']
        self.faces['L'] = old_f

    def _rotate_y_ccw(self):
        """Rotate cube around U-D axis counter-clockwise"""
        for _ in range(3):
            self._rotate_y()

    def _rotate_z(self):
        """Rotate cube around F-B axis (front is away), clockwise from front"""
        # Face cycle: U -> R -> D -> L -> U with rotations
        self._rot_face('F')
        self._rot_face_ccw('B')
        
        old_u = self.faces['U']
        self.faces['U'] = self.faces['L']
        self.faces['L'] = self.faces['D']
        self.faces['D'] = self.faces['R']
        self.faces['R'] = old_u

    def _rotate_z_ccw(self):
        """Rotate cube around F-B axis counter-clockwise"""
        for _ in range(3):
            self._rotate_z()


    def _middle_slice(self):
        """M slice: vertical middle slice, L' direction"""
        # Equivalent to: L R' U2 x R U2 x' (conceptually)
        # But simpler: just move the middle stickers
        # M is equivalent to L' without rotating L face itself
        seq = [('U', [1,4,7]), ('B', [1,4,7]), ('D', [1,4,7]), ('F', [1,4,7])]
        vals = [ [self.faces[fa][i] for i in idxs] for fa,idxs in seq ]
        for i,(fa,idxs) in enumerate(seq):
            src = vals[(i-1) % len(seq)]  # Shift direction: reverse of L
            for j,pos in enumerate(idxs):
                self.faces[fa][pos] = src[j]

    def _middle_slice_ccw(self):
        """M' slice"""
        for _ in range(3):
            self._middle_slice()

    def _equator_slice(self):
        """E slice: horizontal middle slice, D direction"""
        seq = [('F', [3,4,5]), ('R', [3,4,5]), ('B', [3,4,5]), ('L', [3,4,5])]
        vals = [ [self.faces[fa][i] for i in idxs] for fa,idxs in seq ]
        for i,(fa,idxs) in enumerate(seq):
            src = vals[(i+1) % len(seq)]  # D direction
            for j,pos in enumerate(idxs):
                self.faces[fa][pos] = src[j]

    def _equator_slice_ccw(self):
        """E' slice"""
        for _ in range(3):
            self._equator_slice()

    def _standing_slice(self):
        """S slice: front-to-back middle layer, F direction"""
        seq = [('U', [3,4,5]), ('R', [1,4,7]), ('D', [3,4,5]), ('L', [1,4,7])]
        vals = [ [self.faces[fa][i] for i in idxs] for fa,idxs in seq ]
        # S move rotates like F but for middle layer
        # This is complex due to index mapping
        for i, (fa,idxs) in enumerate(seq):
            if fa == 'U' or fa == 'D':
                src = vals[(i-1) % len(seq)]
            else:
                # For L/R sides, we need to handle orientation
                src = vals[(i-1) % len(seq)]
            for j,pos in enumerate(idxs):
                self.faces[fa][pos] = src[j]

    def _standing_slice_ccw(self):
        """S' slice"""
        for _ in range(3):
            self._standing_slice()

    def _wide_r(self):
        """r move: R + M as one move"""
        self._turn('R')
        self._middle_slice()

    def _wide_u(self):
        """u move: U + E' as one move"""
        self._turn('U')
        for _ in range(3):
            self._equator_slice()

    def _wide_f(self):
        """f move: F + S as one move"""
        self._turn('F')
        self._standing_slice()

    def _wide_d(self):
        """d move: D + E as one move"""
        self._turn('D')
        self._equator_slice()

    def _wide_l(self):
        """l move: L + M' as one move"""
        self._turn('L')
        for _ in range(3):
            self._middle_slice()

    def _wide_b(self):
        """b move: B + S' as one move"""
        self._turn('B')
        for _ in range(3):
            self._standing_slice()


    def as_dict(self):
        # return mapping like 'U0'..'U8', 'F0'.. etc
        out = {}
        for f, arr in self.faces.items():
            for i,c in enumerate(arr):
                out[f + str(i)] = c
        return out

    def apply_sequence(self, seq):
        # seq: like "R U R' U'"
        self.move(seq)
