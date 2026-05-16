# AI Snake Battle Arena (University AI Assignment)

![AI Snake Battle Arena banner](banner.svg)

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-PyQt6-41cd52)](https://pypi.org/project/PyQt6/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A two-snake battle version of the classic Snake game with selectable **AI algorithms** and a **PyQt6** interface. The main goal is educational: compare multiple AI decision-making approaches (search, game theory, local optimization) in a simple grid world.

This project was developed and submitted as a **university assignment for the Artificial Intelligence course**.

## What the “AI vs AI” mode means

In **AI vs AI**, **both** snakes are controlled by AI. This is intended for algorithm comparison.

To play yourself:
- Choose **Human vs AI** (you control Snake 1 🟢)
- Or choose **Human vs Human** (local multiplayer)

## AI concepts used (from the code)

- **State-space search** on a grid (neighbors, visited sets, paths)
- **Heuristic design** (Manhattan distance) for informed search
- **Adversarial search / game theory** (Minimax and Alpha-Beta)
- **Local search / optimization** (Hill Climbing)
- **Gradient-inspired navigation** (vector toward fruits)
- **Strategy modulation** via difficulty and “thinking style” modifiers

## Algorithms implemented

Implemented in [algorithms.py](algorithms.py) and selectable from the GUI:

- BFS (Breadth-First Search)
- DFS (Depth-First Search)
- A* Search
- UCS (Uniform Cost Search)
- Greedy Best-First Search
- Minimax
- Alpha-Beta Pruning
- Hill Climbing
- Gradient-Based Movement
- Custom Strategy (hybrid rule-based)

## Features (implemented)

- Game modes:
  - **AI vs AI**
  - **Human vs AI**
  - **Human vs Human**
- Per-player configuration (when the player is AI):
  - **Difficulty**: Easy/Medium/Hard/Extreme
  - **Thinking style**: Aggressive/Defensive/Balanced/Cautious
- Select an AI algorithm for each AI-controlled snake
- Adjustable **map size** (8×8 to 50×50)
- Match statistics displayed in the HUD (score, length, fruits, algorithm name)
- Visual styling: dark theme, gradients, glow effects

## Game rules (as implemented)

- The arena is **wrap-around (toroidal)**: going off one edge appears on the opposite edge.
- A snake loses when its head collides with the **opponent’s body**.
- Self-collision and wall-collision deaths are disabled in the current implementation.

## Technologies

- **Language**: Python
- **GUI**: PyQt6
- **AI / algorithms**: implemented using Python standard library data structures (heapq, deque, etc.)

Note: `numpy` and `scipy` are listed in [text/requirements.txt](text/requirements.txt) and checked by the Windows launcher, but the current Python source code does not import them directly.

## Installation

### Option A (Windows, easiest): one-click launcher

1. Install **Python 3.12+** and ensure “Add Python to PATH” is enabled.
2. Double-click [LAUNCH.bat](LAUNCH.bat).
   - It checks Python and installs dependencies automatically.

Alternative launchers (wrappers) are provided: [run.bat](run.bat), [start.bat](start.bat), [install_and_run.bat](install_and_run.bat).

### Option B (manual)

```bash
pip install -r text/requirements.txt
python main.py
```

## How to use

1. Start the game.
2. Click **Play Game**.
3. Select a mode:
   - **AI vs AI** / **Human vs AI** / **Human vs Human**
4. Choose algorithms (for AI players).
5. Open **Advanced Settings** to set difficulty/thinking style and map size.
6. Click **START BATTLE**.

## Controls

During the match:

- Player 1 (Snake 🟢): Arrow keys
- Player 2 (Snake 🟣): I / J / K / L
- Space: Pause/Resume
- R: Restart match
- ESC: Return to menu

## Project structure

```text
.
├─ algorithms.py
├─ game.py
├─ gui.py
├─ main.py
├─ LAUNCH.bat
├─ run.bat
├─ start.bat
├─ install_and_run.bat
├─ banner.svg
├─ README.md
├─ PROJECT_COMPLETE.txt
└─ text/
   ├─ CONFIGURATION_GUIDE.txt
   ├─ FEATURES.txt
   ├─ FIXES_COMPLETED.txt
   ├─ HOW_TO_START.txt
   ├─ INSTRUCTIONS.txt
   ├─ QUICKSTART.txt
   └─ requirements.txt
```

## Screenshots

Add screenshots/GIFs after you run the game (recommended):
- Main menu
- Game mode selection
- Advanced settings tabs
- In-game HUD
- Game over screen

## Known limitations

- **Speed slider / game speed**: the GUI updates the `game_speed` value, but the current game loop runs on a fixed timer interval in the GUI.
- Some documents in `text/` describe features or behavior at a high level; the authoritative source is the code in [game.py](game.py), [algorithms.py](algorithms.py), and [gui.py](gui.py).

## Author

- Mohmed-Dyaa-Al-Arja (GitHub)

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
