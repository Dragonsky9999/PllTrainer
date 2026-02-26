#!/usr/bin/env python3
import tkinter as tk
from src.pll_trainer.gui import PllTrainerGUI
import signal
import sys

def main():
    root = tk.Tk()
    # ensure Ctrl-C quits the Tk mainloop cleanly instead of raising
    def _sigint_handler(signum, frame):
        try:
            root.quit()
        except Exception:
            pass

    signal.signal(signal.SIGINT, _sigint_handler)
    app = PllTrainerGUI(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        # fallback: ensure process exits cleanly
        pass

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
