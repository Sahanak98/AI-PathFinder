# AI PATHFINDER
### Intelligent Shortest Path Navigation System Using A* Search Algorithm

A full-stack educational web application built for a 5th-semester Information Science Engineering Artificial Intelligence Programming Assignment.

The actual **A* Search Algorithm** is implemented **100% from scratch in Python** inside [`astar.py`](astar.py) using the **Manhattan Distance** heuristic and Python's `heapq` priority queue. The frontend communicates with the Python **Flask** backend via JSON REST API requests (`POST /api/search` and `POST /api/compare`).

---

## Project Structure

```text
AI-PathFinder/
│
├── app.py                     # Flask web server & REST API endpoints
├── astar.py                   # Core A* Search (and optional Dijkstra comparison)
├── requirements.txt           # Python dependencies (Flask)
├── README.md                  # Quick setup, run, and test instructions
├── STUDENT_CODE_GUIDE.md      # Beginner-friendly walkthrough + 28 viva Q&A
├── PROJECT_REPORT.md          # Complete 21-section academic project report
│
├── templates/
│   ├── base.html              # Shared layout (navbar, footer)
│   ├── index.html             # Home page
│   ├── visualizer.html        # Interactive 25x35 pathfinding visualizer
│   ├── learn.html             # Algorithm learning guide, pseudocode & flowchart
│   └── about.html             # About project, architecture & applications
│
├── static/
│   ├── css/
│   │   └── style.css          # Dark navy & electric blue responsive stylesheet
│   └── js/
│       ├── main.js            # Mobile navigation helper
│       └── visualizer.js      # Grid UI, API calls, playback & export controller
│
└── tests/
    └── test_astar.py          # Automated unittest suite (13 test cases)
```

---

## Key Features

- **From-Scratch Python A* Engine (`astar.py`)**: 4-directional movement (Up, Down, Left, Right), unit step cost = 1, Manhattan distance heuristic, `heapq` min-priority queue, parent reconstruction, and full edge-case handling.
- **Interactive 25 × 35 Grid Visualizer**: Click/drag to draw or erase walls, move start & destination, generate random obstacles or recursive-division mazes, and load preset layouts.
- **Real Search Replay**: Animates the exact explored-node sequence, open/frontier nodes, and final shortest path returned by Python.
- **Playback Controls**: Adjustable speed slider, Pause/Resume, and Step Forward / Step Back.
- **G / H / F Cost Inspector**: Inspect exact Python-calculated `g(n)`, `h(n)`, `f(n)`, status, and parent coordinate for any discovered cell.
- **Optional A* vs Dijkstra Comparison**: Runs both algorithms in Python on the exact same grid and compares explored nodes, optimal cost, and execution time.
- **Downloadable Results**: Export real metrics and path coordinates as JSON or CSV.

---

## Setup & Installation

### 1. Verify Python Version
Python **3.9 or newer** is recommended. Check with:
```bash
python --version
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Running the Application

Start the Flask server:
```bash
python app.py
```

Then open your browser and visit:
```text
http://127.0.0.1:5000
```

You can also run the standalone Python console demo of A*:
```bash
python astar.py
```

---

## Running Automated Tests

Execute the unit test suite (including optimality verification against an independent BFS oracle):
```bash
python -m unittest discover -s tests -v
```

---

## Grid Color Legend

| Color | Meaning |
|---|---|
| Green (`S`) | Starting position |
| Red (`G`) | Destination position |
| Black / Dark grey | Obstacles (walls) |
| Yellow | Explored (closed) nodes |
| Light blue | Open / frontier nodes |
| Bright blue | Final optimal shortest path |
| White / light grey | Empty walkable cell |

---

## API Endpoints

- `GET /api/health` — Backend status check.
- `POST /api/search` — Runs `astar_search` (default) or `dijkstra_search` on `{ grid, start, goal, algorithm }`.
- `POST /api/compare` — Runs both A* and Dijkstra on `{ grid, start, goal }` and returns side-by-side comparison metrics.
