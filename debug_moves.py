#!/usr/bin/env python3
"""
Check if the issue is color scheme mismatch.
Standard CFOP convention uses Yellow on top, but we might have White on top.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.cube import Cube

def test_simple_moves():
    """Test basic move sequences"""
    print("Testing basic moves on solved cube:")
    
    c = Cube()
    print(f"Initial U face: {[c.as_dict()[f'U{i}'] for i in range(9)]}")
    print(f"U center color: {c.as_dict()['U4']}")
    
    c.apply_sequence("R")
    u_face_after_r = [c.as_dict()[f'U{i}'] for i in range(9)]
    print(f"After R: U face = {u_face_after_r}")
    
    c2 = Cube()
    c2.apply_sequence("U")
    u_face_after_u = [c2.as_dict()[f'U{i}'] for i in range(9)]
    print(f"After U: U face = {u_face_after_u}")
    print(f"  (should be same as initial since U move doesn't affect U stickers)")

def test_rfr_sequence():
    """Test R F R' - this is a basic move sequence"""
    print("\nTesting R F R' sequence:")
    
    c = Cube()
    original = [c.as_dict()[f'U{i}'] for i in range(9)]
    print(f"Before: {original}")
    
    c.apply_sequence("R F R'")
    after = [c.as_dict()[f'U{i}'] for i in range(9)]
    print(f"After: {after}")
    print(f"Changed? {original != after}")

def test_rur_sequence():
    """Test R U R' U' - from Sune"""
    print("\nTesting R U R' U' sequence (part of Sune):")
    
    c = Cube()
    original = [c.as_dict()[f'U{i}'] for i in range(9)]
    print(f"Before: {original}")
    
    c.apply_sequence("R U R' U'")
    after = [c.as_dict()[f'U{i}'] for i in range(9)]
    print(f"After: {after}")
    print(f"Unique colors: {set(after)}")

def check_color_distribution():
    """Check if colors are as expected"""
    print("\nColor distribution in solved cube:")
    
    c = Cube()
    colors_per_face = {}
    for face in ['U', 'R', 'F', 'D', 'L', 'B']:
        colors = [c.as_dict()[f'{face}{i}'] for i in range(9)]
        colors_per_face[face] = set(colors)
        print(f"{face} face: {colors_per_face[face]}")
    
    all_colors = {}
    d = c.as_dict()
    for key, col in d.items():
        all_colors[col] = all_colors.get(col, 0) + 1
    
    print(f"\nTotal color counts: {all_colors}")
    print(f"Expected: each color should appear 9 times")

def test_cube_rotation_moves():
    """Test if y/x/z rotations work properly"""
    print("\nTesting cube rotation (y move):")
    
    c = Cube()
    original_f = [c.as_dict()[f'F{i}'] for i in range(9)]
    
    c.apply_sequence("y")
    after_f = [c.as_dict()[f'F{i}'] for i in range(9)]
    
    print(f"F face before y: {set(original_f)}")
    print(f"F face after y: {set(after_f)}")
    print(f"(After y rotation, front face should be what was right original)")

if __name__ == '__main__':
    test_simple_moves()
    test_rfr_sequence()
    test_rur_sequence()
    check_color_distribution()
    test_cube_rotation_moves()
