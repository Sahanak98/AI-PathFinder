# PROJECT REPORT
# AI PATHFINDER
## Intelligent Shortest Path Navigation System Using A* Search Algorithm

---

## 1. Title Page

- **Project Title:** AI PATHFINDER — Intelligent Shortest Path Navigation System
- **Subject:** Artificial Intelligence Programming Assignment
- **Semester:** 5th Semester, Information Science Engineering
- **Core Algorithm:** A* Search Algorithm (Python, from scratch)
- **Heuristic Used:** Manhattan Distance (`|x1 - x2| + |y1 - y2|`)
- **Backend / Frontend:** Python 3, Flask 3 / HTML5, CSS3, JavaScript
- **Student Name:** *[Insert Name]*
- **USN / Roll Number:** *[Insert USN]*
- **Department:** Department of Information Science and Engineering
- **Institution:** *[Insert College Name]*
- **Submission Date:** *[Insert Date]*

---

## 2. Abstract

**AI PATHFINDER** is an interactive, grid-based shortest path navigation web application developed using **Python** and **Flask**. The primary objective is to implement the **A* Search Algorithm** completely from scratch using Python's `heapq` priority queue and the **Manhattan distance** heuristic function, without relying on prebuilt pathfinding libraries.

Users can configure a 25 × 35 grid by placing starting and destination positions, drawing or erasing obstacles, loading preset obstacle configurations, or generating random obstacles and mazes. When a search is triggered, the frontend sends the grid state to the Python Flask backend (`POST /api/search`). Python validates the input, executes A*, tracks explored nodes and parent pointers, measures real execution time with `time.perf_counter()`, and returns the optimal path and exact statistics as JSON. The frontend then replays the real search sequence visually and provides step-by-step playback, G/H/F cost inspection, an optional Dijkstra comparison, and downloadable results.

---

## 3. Problem Statement

Develop a grid-based navigation system that finds an optimal path between two selected locations in an environment containing obstacles using the **A* search algorithm**.

**Mandatory Requirements:**
1. Create a grid containing obstacles.
2. Select source and destination positions.
3. Implement A* using Manhattan distance as the heuristic.
4. Display the optimal path and total path cost.

**Expected Output:** A visual representation of the optimal route along with accurate performance metrics.

---

## 4. Objectives

1. Implement the A* Search Algorithm from scratch in Python using `heapq` and four-directional unit-cost movement.
2. Use the admissible and consistent Manhattan distance heuristic to guarantee optimal shortest paths.
3. Handle all important edge cases safely (blocked start/destination, unreachable goal, identical start/goal, out-of-bounds coordinates, duplicate queue entries, and malformed grids).
4. Separate backend AI computation from frontend presentation using a Python Flask REST API.
5. Visualize the real Python search trace (open/frontier nodes, explored nodes, and final shortest path) along with total path cost, explored node count, obstacles, and execution time.
6. Support student learning through clear explanations, G/H/F cost inspection, pseudocode, flowchart, and optional comparison against Dijkstra's algorithm.

---

## 5. Introduction

Shortest path finding is a fundamental problem in Artificial Intelligence, graph theory, robotics, and modern navigation systems. Given a discrete map containing walkable cells and obstacles, an intelligent agent must determine a valid, minimum-cost route from a starting cell to a destination cell.

While uninformed search algorithms such as Breadth-First Search (BFS) and Dijkstra's algorithm guarantee shortest paths on unit-cost grids, they expand outward in all directions without exploiting knowledge about where the destination lies. **A* Search** improves efficiency dramatically by incorporating a heuristic estimate of remaining distance while still guaranteeing optimality.

---

## 6. AI Concepts Used

- **Intelligent Search & State-Space Representation:** Each walkable grid cell `(row, col)` is a state; valid Up/Down/Left/Right moves represent unit-cost state transitions.
- **Informed Search:** Uses problem-specific knowledge (heuristic) to prioritize promising states over unpromising ones.
- **Heuristic Function `h(n)`:** Estimates remaining cost to reach the goal. Manhattan distance is both **admissible** (never overestimates) and **consistent** for 4-way movement.
- **A* Search Algorithm:** Combines uniform-cost search (`g(n)`) with greedy best-first search (`h(n)`) via `f(n) = g(n) + h(n)`.

---

## 7. Existing Approach and Proposed System

| Aspect | Existing / Uninformed Approach (e.g., Dijkstra / Manual) | Proposed System (AI PATHFINDER with A*) |
|---|---|---|
| Search Guidance | Blind expansion in all directions (`h(n) = 0`) | Goal-directed expansion via Manhattan heuristic |
| Explored Nodes (Open 25×35) | 594 nodes explored | **25 nodes explored** (95.79% fewer) |
| Optimality | Optimal (unit cost) | **Optimal** (guaranteed by admissible heuristic) |
| Visualization | Often console-only text output | Interactive 25×35 web visualizer with step-by-step replay |
| Cost Transparency | Hard to inspect intermediate nodes | Interactive G, H, F, and Parent inspector |

---

## 8. Hardware and Software Requirements

### Hardware Requirements
- Processor: Dual-core Intel / AMD (1.8 GHz or higher)
- RAM: Minimum 4 GB (8 GB recommended)
- Disk Space: ~100 MB free space
- Display: Standard laptop, tablet, or desktop monitor

### Software Requirements
- Operating System: Windows 10/11, Linux, or macOS
- Language: Python 3.11 (compatible with Python 3.9+)
- Backend Framework: Flask 3.1.3
- Frontend: HTML5, CSS3, Vanilla JavaScript
- Web Browser: Modern Chrome, Edge, Firefox, or Safari
- Testing: Python standard library `unittest`

---

## 9. System Architecture

The system follows a strict three-layer client-server architecture ensuring that pathfinding calculations occur exclusively in Python:

```text
+-----------------------+        POST /api/search        +-----------------------+
|   Frontend (Browser)  |  --------------------------->  |  Flask Backend        |
|  HTML5 / CSS3 / JS    |        JSON (grid, S, G)       |       (app.py)        |
|                       |  <---------------------------  |                       |
|  25x35 Grid & Replay  |    JSON (path, events, stats)  |  Validation & Routing |
+-----------------------+                                +-----------+-----------+
                                                                     |
                                                                     | Python call
                                                                     v
                                                         +-----------------------+
                                                         |   AI Search Engine    |
                                                         |      (astar.py)       |
                                                         |  A* & Dijkstra        |
                                                         |  heapq + Manhattan    |
                                                         +-----------------------+
```

---

## 10. Flowchart

```text
[Start: Receive Grid, Start (S), Goal (G)]
                   |
                   v
      [Validate Inputs & Bounds] --(Invalid)--> [Return Error Message]
                   | (Valid)
                   v
   [Initialize open_heap, g_score[S]=0,
    push S with f = 0 + Manhattan(S,G)]
                   |
                   v
         < open_heap empty? > --(Yes)--> [Return No Path Found]
                   | (No)
                   v
    [Pop node 'current' with lowest f(n)]
                   |
                   v
      < current in closed_set? > --(Yes)--> (Loop back to open_heap check)
                   | (No)
                   v
       [Add current to closed_set]
                   |
                   v
         < current == Goal? > --(Yes)--> [Reconstruct Path via came_from]
                   | (No)                         |
                   v                              v
   [Inspect 4 neighbors (U, D, L, R);      [Return Optimal Path,
    ignore obstacles & closed_set;          Cost & Statistics]
    if tentative_g < g_score[neighbor],
    update parent, g, h, f & push]
                   |
                   +---------------------> (Loop back to open_heap check)
```

---

## 11. A* Algorithm and Pseudocode

```text
function A_STAR(grid, start, goal):
    open_heap = MinPriorityQueue()
    push (f = h(start, goal), h = h(start, goal), counter = 0, start) into open_heap
    came_from = {}
    g_score = {start: 0}
    closed_set = set()

    while open_heap is not empty:
        current = pop node with lowest (f, h, counter) from open_heap

        if current in closed_set:
            continue
        add current to closed_set

        if current == goal:
            return RECONSTRUCT_PATH(came_from, goal)

        for each valid walkable neighbor in [Up, Down, Left, Right]:
            if neighbor in closed_set:
                continue

            tentative_g = g_score[current] + 1

            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                h = |neighbor.row - goal.row| + |neighbor.col - goal.col|
                f = tentative_g + h
                push (f, h, counter++, neighbor) into open_heap

    return NO_PATH_FOUND
```

---

## 12. Manhattan Distance Explanation

For two grid cells `A = (x1, y1)` and `B = (x2, y2)`, the **Manhattan distance** is:

```text
h(A, B) = |x1 - x2| + |y1 - y2|
```

Because diagonal movement is disallowed and every horizontal or vertical move costs `1`, it is impossible to travel between `A` and `B` in fewer than `|x1 - x2| + |y1 - y2|` steps. Therefore:
- **Admissible:** `h(n) <= h*(n)` always holds.
- **Consistent:** `h(n) <= 1 + h(n')` holds for every adjacent cell `n'`.
- **Zero at Goal:** `h(goal, goal) = 0`.

---

## 13. Python Implementation Overview

The backend consists of two modular Python files:

- **`astar.py`**: Contains `manhattan_distance()`, `is_valid_position()`, `validate_inputs()`, `count_obstacles()`, `get_neighbors()`, `reconstruct_path()`, `_build_node_details()`, `_run_search()`, `astar_search()`, and optional `dijkstra_search()`. Uses `heapq` for min-heap priority management and `time.perf_counter()` for accurate timing.
- **`app.py`**: Configures the Flask application, serves the four website templates (`/`, `/visualizer`, `/learn`, `/about`), enforces basic payload validation limits, and exposes `/api/health`, `/api/search`, and `/api/compare`.

---

## 14. Website Implementation

The web interface uses a modern **dark navy and electric blue** responsive theme with four pages:

1. **Home (`index.html`)**: Project introduction, problem statement, A* overview, features, workflow, and AI concepts.
2. **Visualizer (`visualizer.html`)**: Interactive 25 × 35 grid with color legend (Green start, Red destination, Dark obstacles, Yellow explored, Light blue frontier, Bright blue shortest path, Light grey empty), drawing tools, random obstacle/maze generators, playback controls (Speed, Pause/Resume, Step Forward/Back), real Python metrics panel, G/H/F cost inspector, optional A* vs Dijkstra comparison, and JSON/CSV export.
3. **Algorithm Guide (`learn.html`)**: Explanations of AI, informed search, heuristic functions, Manhattan distance, G/H/F costs, worked numerical example, pseudocode, and SVG flowchart.
4. **About (`about.html`)**: Problem statement, objectives, technology stack, system architecture SVG diagram, assignment rubric alignment, and real-world applications.

---

## 15. Test Cases

Automated tests are implemented in `tests/test_astar.py` using Python's `unittest` framework. Every valid path is verified for:
- Starting at the selected source and ending at the destination.
- Strictly 4-directional unit-cost steps within bounds.
- Zero obstacle intersections and zero duplicate node expansions.
- Exact optimal cost verified against an independent BFS shortest-cost oracle.
- Consistency of `f = g + h` and Manhattan `h` for every entry in `node_details`.

Test cases executed: **13 tests** covering empty grid, multiple obstacles, narrow passage, blocked destination, blocked source, no possible path, identical start/goal, multiple source/destination orientations, 25×35 barrier layout, A* vs Dijkstra node efficiency, invalid coordinates/malformed grids, node detail cost invariants, and Manhattan distance calculation. All **13/13 tests passed** in `0.027s`.

---

## 16. Actual Execution Results

The following results were genuinely executed and recorded using `astar.py` in Python 3.11.9 on this system (timings reflect a single measured run and may vary slightly across executions):

| Test Scenario | Grid Size | Obstacles | Path Found | Optimal Cost | A* Explored | A* Time (ms) | Dijkstra Explored | Dijkstra Time (ms) |
|---|---|---:|:---:|---:|---:|---:|---:|---:|
| Empty Grid | 8 × 10 | 0 | Yes | 12 | 13 | 0.1247 | 76 | 0.3557 |
| Multiple Obstacles | 5 × 7 | 11 | Yes | 12 | 16 | 0.0657 | 24 | 0.0828 |
| Narrow Passage | 5 × 5 | 4 | Yes | 12 | 16 | 0.0665 | 21 | 0.0751 |
| Blocked Destination | 3 × 3 | 1 | Rejected (`valid=False`) | N/A | 0 | 0.0000 | 0 | 0.0000 |
| No Possible Path | 5 × 5 | 7 | No | N/A | 9 | 0.0418 | 9 | 0.0335 |
| Same Start & Goal | 3 × 3 | 0 | Yes | 0 | 1 | 0.0006 | 1 | 0.0002 |
| Open Grid | 25 × 35 | 0 | Yes | 24 | 25 | 0.1335 | 594 | 3.1361 |
| Twin Barriers | 25 × 35 | 38 | Yes | 70 | 502 | 2.2366 | 797 | 3.0442 |

**Observation:** On the 25 × 35 open grid, A* explored **25 nodes vs Dijkstra's 594 nodes** (**95.79% reduction**), while returning the exact same optimal cost (`24`). On the 25 × 35 twin-barriers grid, A* explored **502 nodes vs 797 nodes** (**37.01% reduction**) with identical optimal cost (`70`).

---

## 17. Screenshots Section

> *Placeholders below are intentionally left blank until the student captures screenshots while demonstrating the live application.*

- **Figure 17.1:** Home Page (`http://127.0.0.1:5000/`) — *[Insert Screenshot Here]*
- **Figure 17.2:** Pathfinding Visualizer with 25 × 35 Grid & Obstacles — *[Insert Screenshot Here]*
- **Figure 17.3:** A* Search Animation & Optimal Shortest Path Result — *[Insert Screenshot Here]*
- **Figure 17.4:** Cell G, H, F Cost Inspector Panel — *[Insert Screenshot Here]*
- **Figure 17.5:** A* vs Dijkstra Comparison Chart — *[Insert Screenshot Here]*
- **Figure 17.6:** Algorithm Learning Page & Flowchart — *[Insert Screenshot Here]*
- **Figure 17.7:** Terminal Output of `python -m unittest discover -s tests -v` — *[Insert Screenshot Here]*

---

## 18. Applications

1. GPS and road map route navigation systems.
2. Autonomous mobile robotics and SLAM path planning.
3. Warehouse picking robots (e.g., grid-aisle automation).
4. Video game AI and non-player character (NPC) movement.
5. Indoor emergency evacuation route computation.
6. Network packet routing across weighted topologies.

---

## 19. Advantages and Limitations

### Advantages
- Guaranteed optimal shortest path on unit-cost 4-direction grids.
- Complete: always finds a solution if one exists.
- Dramatically fewer explored nodes than uninformed search on most maps.
- Transparent visualization of real Python execution trace, costs, and metrics.
- Beginner-friendly, modular, well-commented Python code.

### Limitations
- Higher memory consumption (`O(N)`) than iterative-deepening methods on massive graphs.
- Current movement model is restricted to 4 directions with uniform step cost `1` (no diagonal moves or terrain weights).
- Worst-case behavior can still approach Dijkstra on dead-end traps or unreachable targets.

---

## 20. Conclusion

AI PATHFINDER successfully fulfills all mandatory requirements of the Artificial Intelligence programming assignment. The A* Search Algorithm was implemented cleanly from scratch in Python using Manhattan distance and `heapq`, validated across 13 automated unit tests, and integrated into a responsive Flask web application with interactive visualization, cost inspection, playback controls, comparison with Dijkstra's algorithm, and downloadable execution results.

---

## 21. References

1. Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). *A Formal Basis for the Heuristic Determination of Minimum Cost Paths*. IEEE Transactions on Systems Science and Cybernetics.
2. Russell, S., & Norvig, P. *Artificial Intelligence: A Modern Approach*. Pearson.
3. Python Software Foundation. *`heapq` — Heap queue algorithm (Python Standard Library Documentation)*. https://docs.python.org/3/library/heapq.html
4. Pallets Projects. *Flask Documentation*. https://flask.palletsprojects.com/
