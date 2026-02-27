import tkinter as tk
from tkinter import messagebox
from .game import GameEngine
import threading
import traceback

# display colors mapping to Tkinter backgrounds
COLOR_BG = {
    None: 'lightgray',
    'R': 'red',
    'G': 'green',
    'O': 'orange',
    'B': 'blue',
    'W': 'yellow',  # treat white as yellow for up-face display
    'Y': 'yellow'
}

# colors used for cycling on side inputs (blank + four side faces)
CYCLE_COLORS = [None, 'R', 'G', 'O', 'B']

# opposite colors map (used to exclude impossible color opposite of U center)
OPPOSITE = {'W':'Y','Y':'W','R':'O','O':'R','G':'B','B':'G'}

class PllTrainerGUI:
    def __init__(self, master):
        self.master = master
        master.title('PllTrainer (local)')

        self.ge = GameEngine()
        self.frame = tk.Frame(master)
        self.frame.pack(padx=8, pady=8)

        self.info_label = tk.Label(self.frame, text='PllTrainer — 出題と入力は下のエリアで操作')
        self.info_label.grid(row=0, column=0, columnspan=3)

        # --- puzzle display frame ------------------------------------------------
        self.puzzle_frame = tk.LabelFrame(self.frame, text='出題')
        self.puzzle_frame.grid(row=1, column=0, padx=6, pady=6)
        self.display_buttons = {}

        # helper to create a non-clickable display cell
        def make_display(pos, row, col):
            b = tk.Button(self.puzzle_frame, width=4, height=2,
                          bg=COLOR_BG[None], relief='flat',
                          activebackground=COLOR_BG[None])
            b.grid(row=row, column=col, padx=2, pady=2)
            self.display_buttons[pos] = b

        # layout around up face; F face now at bottom, B face at top
        for r in range(3):
            for c in range(3):
                idx = r * 3 + c
                make_display(f'U{idx}', row=1+r, col=1+c)
        make_display('B0', row=0, col=1)
        make_display('B1', row=0, col=2)
        make_display('B2', row=0, col=3)
        make_display('F0', row=4, col=1)
        make_display('F1', row=4, col=2)
        make_display('F2', row=4, col=3)
        make_display('L0', row=1, col=0)
        make_display('L1', row=2, col=0)
        make_display('L2', row=3, col=0)
        make_display('R0', row=1, col=4)
        make_display('R1', row=2, col=4)
        make_display('R2', row=3, col=4)

        # --- input frame ---------------------------------------------------------
        # mirror the net layout used for puzzle display; clickable spots are
        # only the 12 side-top stickers, others are disabled placeholders.
        self.input_frame = tk.LabelFrame(self.frame, text='入力')
        self.input_frame.grid(row=1, column=1, padx=6, pady=6)
        self.input_buttons = {}
        self.current = {}

        def make_input(pos, row, col, clickable):
            if clickable:
                cmd = lambda p=pos: self.cycle(p)
            else:
                cmd = None
            b = tk.Button(self.input_frame, width=4, height=2,
                          bg=COLOR_BG[None], activebackground=COLOR_BG[None],
                          command=cmd)
            b.grid(row=row, column=col, padx=2, pady=2)
            self.input_buttons[pos] = b
            self.current[pos] = None
            if not clickable:
                b.config(state='disabled', relief='flat')

        # build 5x5 grid with F bottom and B top
        for r in range(5):
            for c in range(5):
                if r == 0 and c in (1,2,3):
                    pos = f'B{c-1}'
                    make_input(pos, r, c, clickable=True)
                elif r == 4 and c in (1,2,3):
                    pos = f'F{c-1}'
                    make_input(pos, r, c, clickable=True)
                elif c == 0 and r in (1,2,3):
                    pos = f'L{r-1}'
                    make_input(pos, r, c, clickable=True)
                elif c == 4 and r in (1,2,3):
                    pos = f'R{r-1}'
                    make_input(pos, r, c, clickable=True)
                elif r in (1,2,3) and c in (1,2,3):
                    # up-face placeholder
                    pos = f'U{(r-1)*3 + (c-1)}'
                    make_input(pos, r, c, clickable=False)
                else:
                    pos = f'_{r}_{c}'
                    make_input(pos, r, c, clickable=False)

        # control buttons
        ctrl_frame = tk.Frame(self.frame)
        ctrl_frame.grid(row=2, column=0, columnspan=2, pady=8)
        self.submit_btn = tk.Button(ctrl_frame, text='Submit', command=self.submit)
        self.submit_btn.pack(side='left', padx=6)
        self.next_btn = tk.Button(ctrl_frame, text='Next', command=self.next_round)
        self.next_btn.pack(side='left', padx=6)
        self.show_btn = tk.Button(ctrl_frame, text='Show answer', command=self.show_answer)
        self.show_btn.pack(side='left', padx=6)

        # OLL algorithm display
        self.oll_label = tk.Label(self.frame, text='', font=('TkMonospaceFont', 10), fg='blue')
        self.oll_label.grid(row=3, column=0, columnspan=2, pady=4)

        # status and data info
        self.status = tk.Label(self.frame, text='')
        self.status.grid(row=4, column=0, columnspan=2)
        from .pll_db import PLL_SAMPLE, OLL_SAMPLE
        info = f"PLL count: {len(PLL_SAMPLE)}, OLL count: {len(OLL_SAMPLE)}"
        self.data_label = tk.Label(self.frame, text=info, font=('TkDefaultFont', 8))
        self.data_label.grid(row=5, column=0, columnspan=2)

        self.round = None
        self.next_round()

    def cycle(self, pos):
        # pos will always be an input button (one of the 12 side tops)
        ucenter = self.round['true_map'].get('U4')
        forbidden = OPPOSITE.get(ucenter)
        # cycle only among the four side colors (do not include None in cycle)
        opts_all = ['R', 'G', 'O', 'B']
        opts = [o for o in opts_all if o != forbidden]
        cur = self.current.get(pos)
        if cur is None:
            # first click: set to first available color
            new = opts[0]
        else:
            try:
                i = opts.index(cur)
            except ValueError:
                i = 0
            ni = (i + 1) % len(opts)
            new = opts[ni]
        self.current[pos] = new
        btn = self.input_buttons[pos]
        btn.config(bg=COLOR_BG[new], activebackground=COLOR_BG[new])

    def next_round(self):
        # run generation in background thread to avoid blocking the UI
        def worker():
            try:
                rnd = self.ge.generate_round()
            except Exception:
                err = traceback.format_exc()
                self.master.after(0, lambda: self._on_generation_failed(err))
                return
            self.master.after(0, lambda: self._on_round_ready(rnd))

        # disable controls while generating
        self._set_busy(True)
        threading.Thread(target=worker, daemon=True).start()

    def _on_generation_failed(self, err_text):
        self._set_busy(False)
        self.status.config(text='Generation failed')
        messagebox.showerror('Error', f'Round generation failed:\n{err_text}')

    def _on_round_ready(self, rnd):
        self.round = rnd
        visible = self.round['visible']
        # update display grid
        for p, btn in self.display_buttons.items():
            val = visible.get(p)
            btn.config(bg=COLOR_BG[val], activebackground=COLOR_BG[val])
        # reset input grid: U cells should show the post-OLL uniform up color (disabled),
        # side-top cells start as uncolored and clickable
        true_map = self.round.get('true_map', {})
        for p, btn in self.input_buttons.items():
            self.current[p] = None
            if p.startswith('U'):
                # show true (post-OLL) up-face color but keep disabled
                val = true_map.get(p)
                btn.config(bg=COLOR_BG[val], activebackground=COLOR_BG[val])
            else:
                btn.config(bg=COLOR_BG[None], activebackground=COLOR_BG[None])
        
        # display OLL algorithm
        chosen_oll = self.round.get('chosen_oll', 'Unknown')
        pll_lookup = self.round.get('chosen_pll', 'Unknown')
        from .pll_db import OLL_SAMPLE
        oll_alg = OLL_SAMPLE.get(chosen_oll, '')
        self.oll_label.config(text=f'OLL: {chosen_oll}  {oll_alg}')
        
        self.status.config(text=f"Variants matching visible: {len(self.round.get('matching_keys',[]))}")
        self._set_busy(False)

    def _set_busy(self, busy: bool):
        # disable/enable control and input buttons
        state = 'disabled' if busy else 'normal'
        for p, btn in self.input_buttons.items():
            # keep up-face placeholders disabled
            if p.startswith('U') or p.startswith('_'):
                continue
            btn.config(state=state)
        for w in (self.submit_btn, self.next_btn, self.show_btn):
            try:
                w.config(state=state)
            except Exception:
                pass
        if busy:
            self.status.config(text='Generating...')

    def submit(self):
        guessable = self.round['guessable']
        true = self.round['true_map']
        total = 0
        correct = 0
        details = []
        for p,v in guessable.items():
            if v is None:
                continue
            total += 1
            user = self.current.get(p)
            if user == true.get(p):
                correct += 1
                details.append(f"{p}: OK")
            else:
                details.append(f"{p}: NG (your={user} true={true.get(p)})")

        messagebox.showinfo('Result', f'You got {correct}/{total} guessable correct.\n' + '\n'.join(details[:40]))

    def show_answer(self):
        tm = self.round['true_map']
        s = []
        s.append('=== 正解（OLL適用後のLL layer）===')
        s.append('U face (上面):')
        for r in range(3):
            s.append('  ' + ' '.join(str(tm[f'U{i}']) for i in range(r*3, (r+1)*3)))
        s.append('')
        s.append('Side faces (上段3マス):')
        s.append('F (前面): ' + ' '.join(str(tm[f'F{i}']) for i in range(3)))
        s.append('R (右面): ' + ' '.join(str(tm[f'R{i}']) for i in range(3)))
        s.append('B (奥面): ' + ' '.join(str(tm[f'B{i}']) for i in range(3)))
        s.append('L (左面): ' + ' '.join(str(tm[f'L{i}']) for i in range(3)))
        messagebox.showinfo('Solution', '\n'.join(s))
