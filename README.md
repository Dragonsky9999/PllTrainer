PllTrainer — minimal prototype

This is a minimal prototype of a PllTrainer game engine (CLI) with:

- Cube simulator supporting basic face turns and, as of recent updates, full x/y/z rotations
  as well as slice/wide moves so any valid PLL/OLL notation can be executed
- Small PLL registry (sample algorithms)
- Game engine that generates pre-OLL states from a chosen PLL + random AUF
- Visibility and guessability logic for comparing user input against PLL dictionary

Run:

```bash
python3 run_game.py          # CLI mode
python3 run_gui.py           # launch GUI (requires tkinter)
```

To populate the full PLL/OLL dataset you can fetch from the wiki (internet needed):

```bash
python3 run_fetch_algs.py
```

This generates `data/pll.json` (22 PLLs) and `data/oll.json` (57 OLLs) used by the engine.

```bash
ls data
```
This is a starting point — expand the PLL database and UI as needed.

Note: the loader validates each PLL/OLL by applying it to a solved cube and
ensuring the bottom two layers remain solved (up to cube rotation).  Any
algorithms that fail this sanity check are logged and **excluded from the
runtime generation lists**, but the full set is still retained in memory.  This
way you can inspect or restore invalid entries later while ensuring scrambles
remain feasible.