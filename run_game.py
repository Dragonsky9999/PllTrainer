#!/usr/bin/env python3
from src.pll_trainer.game import GameEngine, VISIBLE_POS, INPUT_POS

def pretty_print_visible(visible):
    print("Visible stickers:")
    print("Up:")
    u = [visible[f'U{i}'] for i in range(9)]
    for r in range(3):
        print(' '.join(u[r*3:(r+1)*3]))
    print("F top:", ' '.join(visible.get(f'F{i}', '?') for i in range(3)))
    print("R top:", ' '.join(visible.get(f'R{i}', '?') for i in range(3)))

def main():
    ge = GameEngine()
    print("PllTrainer prototype — sample round")
    while True:
        rd = ge.generate_round()
        visible = rd['visible']
        pretty_print_visible(visible)
        info_parts = []
        if 'chosen_pll' in rd:
            info_parts.append(f"PLL={rd['chosen_pll']}")
        if 'chosen_oll' in rd:
            info_parts.append(f"OLL={rd['chosen_oll']}")
        if 'auf' in rd:
            info_parts.append(f"AUF={rd['auf']}")
        if info_parts:
            print('(' + ' '.join(info_parts) + ')')
        print("Enter your guesses for 21 positions. Use single-letter colors (W,R,G,Y,O,B) or leave blank.")
        guesses = {}
        for p in INPUT_POS:
            val = input(f"{p}: ").strip().upper()
            guesses[p] = val if val else None

        # evaluate only guessable positions
        correct = 0
        total_guessable = 0
        for p in INPUT_POS:
            true = rd['true_map'].get(p)
            g = rd['guessable'].get(p)
            if g is None:
                # uncertain
                continue
            total_guessable += 1
            if guesses.get(p) == true:
                correct += 1

        print(f"You got {correct}/{total_guessable} guessable positions correct.")
        show = input("Show full solution? (y/n) ")
        if show.lower().startswith('y'):
            tm = rd['true_map']
            print("U face:")
            for r in range(3):
                print(' '.join(tm[f'U{i}'] for i in range(r*3,(r+1)*3)))
            print("F top:", ' '.join(tm[f'F{i}'] for i in range(3)))
            print("R top:", ' '.join(tm[f'R{i}'] for i in range(3)))
        cont = input("Next? (y/n) ")
        if not cont.lower().startswith('y'):
            break

if __name__ == '__main__':
    main()
