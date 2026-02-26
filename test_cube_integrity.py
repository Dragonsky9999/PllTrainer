#!/usr/bin/env python3
"""
Test cube integrity:
1. Check if basic moves preserve lower layer
2. Check corner/edge parity after moves
3. Check if internal state matches visible output
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.cube import Cube

def test_basic_moves_lower_layer():
    """Test if lower layer stays intact after U/R/F/B/L moves"""
    print("=" * 70)
    print("Testing if basic moves preserve lower layer (D layer)")
    print("=" * 70)
    
    c = Cube()
    
    # Store initial D layer
    initial_d = c.faces['D'].copy()
    
    # Test single move R (should not affect D layer)
    c.apply_sequence("R")
    if c.faces['D'] != initial_d:
        print("✗ R move changed D layer!")
        print(f"  Before: {initial_d}")
        print(f"  After:  {c.faces['D']}")
    else:
        print("✓ R move preserves D layer")
    
    # Reset
    c = Cube()
    initial_d = c.faces['D'].copy()
    c.apply_sequence("U")
    if c.faces['D'] != initial_d:
        print("✗ U move changed D layer!")
    else:
        print("✓ U move preserves D layer")
    
    # Reset
    c = Cube()
    initial_d = c.faces['D'].copy()
    c.apply_sequence("F")
    if c.faces['D'] != initial_d:
        print("✗ F move changed D layer!")
        print(f"  Before: {initial_d}")
        print(f"  After:  {c.faces['D']}")
    else:
        print("✓ F move preserves D layer")

def test_sequence_integrity():
    """Test complex sequence and check if cube can return to solved"""
    print("\n" + "=" * 70)
    print("Testing sequence integrity (should return to solved)")
    print("=" * 70)
    
    c = Cube()
    seq = "R U R' U' R U R' U'"  # Sexy move, 6x = identity
    
    for i in range(6):
        c.apply_sequence(seq)
    
    if c.is_solved():
        print(f"✓ Sequence '{seq}' x6 returns to solved")
    else:
        print(f"✗ Sequence NOT returning to solved after 6x")
        print(f"  Cube state:")
        for face in ['U', 'R', 'F', 'D', 'L', 'B']:
            colors = set(c.faces[face])
            if len(colors) > 1:
                print(f"    {face}: {colors} (should be 1 color)")
        
        # Show sticker breakdown
        print(f"  U face: {c.faces['U']}")
        print(f"  D face: {c.faces['D']}")
        print(f"  Full state:")
        d = c.as_dict()
        for key in sorted(d.keys()):
            print(f"    {key}: {d[key]}")

def count_edge_colors(cube, color):
    """Count how many edges have a given color"""
    d = cube.as_dict()
    edge_positions = [
        ('U1', 'F0'), ('U3', 'L0'), ('U5', 'R0'), ('U7', 'B0'),  # top edges
        ('F1', 'D1'), ('R1', 'D3'), ('B1', 'D7'), ('L1', 'D5'),  # bottom edges
        ('F3', 'L3'), ('F5', 'R3'),  # middle edges F/L and F/R
        ('B3', 'R5'), ('B5', 'L5'),  # middle edges B/R and B/L
    ]
    
    count = 0
    for pos_pair in edge_positions:
        for pos in pos_pair:
            if d.get(pos) == color:
                count += 1
    return count

def test_edge_parity():
    """Check if yellow edge parity is correct"""
    print("\n" + "=" * 70)
    print("Testing edge parity (yellow edges)")
    print("=" * 70)
    
    from pll_trainer.game import GameEngine
    ge = GameEngine()
    
    for i in range(10):
        rnd = ge.generate_round()
        cube = rnd['cube']
        
        # Count yellow edges in pre-OLL state
        # WAIT: we need to check the visible cube, not the internal one
        # Actually, the cube in round is post-OLL
        visible = rnd['visible']
        
        # Count yellow in visible edges (U layer)
        # Visible positions for edges on U: U1, U3, U5, U7
        yellow_u_edges = sum(1 for pos in ['U1', 'U3', 'U5', 'U7'] 
                            if visible.get(pos) == 'Y')
        
        # This should be even
        if yellow_u_edges % 2 != 0:
            print(f"✗ Round {i}: Yellow U-edges = {yellow_u_edges} (ODD!)")
            print(f"  Visible U-edge colors: {[visible.get(f'U{i}') for i in [1,3,5,7]]}")
        else:
            print(f"✓ Round {i}: Yellow U-edges = {yellow_u_edges} (even)")

def test_corner_parity():
    """Check corner twist parity"""
    print("\n" + "=" * 70)
    print("Testing corner twist parity")
    print("=" * 70)
    
    from pll_trainer.game import GameEngine
    ge = GameEngine()
    
    for i in range(10):
        rnd = ge.generate_round()
        cube = rnd['cube']
        d = cube.as_dict()
        
        # Corners U layer: U0, U2, U6, U8 (and their face stickers)
        # Check twist: if U sticker color matches face color, twist = 0
        # Otherwise estimate twist (simplified as 1 or 2)
        
        twist_total = 0
        for pos in ['U0', 'U2', 'U6', 'U8']:
            u_color = d.get(pos, '?')
            # This is tricky without full corner info
            # Simplified: just output the corner states
        
        # For now just report all corner colors on U layer
        u_corners = [d.get(f'U{i}', '?') for i in [0, 2, 6, 8]]
        print(f"Round {i}: U-corner colors = {u_corners}")

def check_d_layer_preservation():
    """Check if D layer gets modified by LL moves"""
    print("\n" + "=" * 70)
    print("Detailed D-layer tracking")
    print("=" * 70)
    
    from pll_trainer.game import GameEngine
    ge = GameEngine()
    
    # Generate one round
    rnd = ge.generate_round()
    cube = rnd['cube']
    
    d = cube.as_dict()
    
    print("Current D-layer state (should only be yellow for solved cube):")
    for i in range(9):
        color = d.get(f'D{i}', '?')
        print(f"  D{i}: {color}")
    
    # Check if D is uniform
    d_colors = set(d.get(f'D{i}') for i in range(9))
    print(f"\nD-layer uniform? {len(d_colors) == 1} (unique colors: {d_colors})")

if __name__ == '__main__':
    test_basic_moves_lower_layer()
    test_sequence_integrity()
    test_edge_parity()
    test_corner_parity()
    check_d_layer_preservation()
