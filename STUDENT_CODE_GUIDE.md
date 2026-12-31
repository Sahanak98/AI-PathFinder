# STUDENT CODE GUIDE & VIVA PREPARATION
### AI PATHFINDER — Complete Beginner-Friendly Explanation

This guide is written so that **you can understand and explain every part of this project independently** during your college evaluation and viva-voce.

---

## A. Python Basics Used in This Project

Here are the core Python concepts used in `astar.py` and `app.py`:

| Concept | Example in Project | Simple Meaning |
|---|---|---|
| **Lists (2D Array)** | `grid[row][col]` | Represents the map as rows and columns (`0` = empty, `1` = obstacle). |
| **Tuples** | `(row, col)` | Immutable coordinate pair used as dictionary keys and set items. |
| **Dictionaries** | `came_from = {}`, `g_score = {}` | Fast key-value lookup tables storing parent nodes and best known costs. |
| **Sets** | `closed_set = set()` | Stores already-explored nodes for instant membership checks (`node in closed_set`). |
| **Functions** | `def manhattan_distance(node, goal):` | Breaks the program into small, reusable, easy-to-explain blocks. |
| **Loops & Conditionals** | `while open_heap:`, `for dr, dc in DIRECTIONS:` | Drives the search until the goal is reached or no path exists. |
| **`heapq` module** | `heapq.heappush(...)`, `heapq.heappop(...)` | Built-in Python min-heap priority queue that always pops the smallest item first. |
| **`time.perf_counter()`** | `start_time = time.perf_counter()` | High-precision timer used to measure real algorithm execution time. |
| **Flask** | `@app.route("/api/search", methods=["POST"])` | Lightweight Python web framework that connects HTML/JS to Python functions. |

---

## B. `astar.py` Explanation (Function by Function)

The **actual A* algorithm lives in [`astar.py`](astar.py)**.

1. **`DIRECTIONS`**
   ```python
   DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
   ```
   Represents the 4 allowed moves: **Up** (`row-1`), **Down** (`row+1`), **Left** (`col-1`), **Right** (`col+1`). Diagonal movement is intentionally disabled, and each move costs `1`.

2. **`manhattan_distance(node, goal)`**
   ```python
   return abs(node[0] - goal[0]) + abs(node[1] - goal[1])
   ```
   Calculates the exact number of horizontal + vertical steps between two cells ignoring obstacles.

3. **`is_valid_position(pos, rows, cols)`**
   Checks `0 <= row < rows and 0 <= col < cols` so the search never goes outside the grid boundaries.

4. **`validate_inputs(grid, start, goal)`**
   Checks every safety condition before searching:
   - Grid is a non-empty rectangular 2D list containing only `0` or `1`.
   - `start` and `goal` are integer pairs (rejecting booleans/floats).
   - `start` and `goal` lie inside grid bounds.
   - Neither `start` nor `goal` is blocked by an obstacle (`1`).

5. **`get_neighbors(node, grid, rows, cols)`**
   Loops over `DIRECTIONS` and returns only neighboring cells that are inside the grid **and** walkable (`grid[next_row][next_col] == 0`).

6. **`reconstruct_path(came_from, current)`**
   Walks backward from the destination (`goal`) to the starting cell using `came_from`, then calls `path.reverse()` so the final route goes Start → Destination.

7. **`_run_search(grid, start, goal, use_heuristic=True)`**
   The core search loop:
   - Handles the special case where `start == goal` (returns cost `0`, path length `1`).
   - Initializes `open_heap`, `came_from`, `g_score`, `h_score`, and `closed_set`.
   - Repeatedly pops the node with the lowest `f` cost.
   - Skips duplicates already in `closed_set`.
   - Stops as soon as `current == goal_pos`.
   - Evaluates neighbors, updates better paths, records visualization events, and pushes candidates onto `open_heap`.
   - Measures real execution time with `time.perf_counter()` and returns a complete JSON-ready dictionary.

8. **`astar_search(grid, start, goal)`** and **`dijkstra_search(grid, start, goal)`**
   - `astar_search` calls `_run_search(..., use_heuristic=True)` → uses Manhattan distance.
   - `dijkstra_search` calls `_run_search(..., use_heuristic=False)` → sets `h(n) = 0`.
   This clearly shows your examiner that **Dijkstra is simply A* with zero heuristic!**

---

## C. A* Algorithm Step by Step (Small 4×4 Example)

Consider this 4×4 grid (`S` = Start at `(0, 0)`, `G` = Goal at `(2, 3)`, `#` = obstacle):

```text
Col:   0   1   2   3
Row 0: S   .   .   .
Row 1: .   #   #   .
Row 2: .   .   .   G
Row 3: .   .   .   .
```

- **Start `(0, 0)`**: `g = 0`, `h = |0-2| + |0-3| = 5`, `f = 5`. Push `(5, 5, 0, (0,0))`.
- **Iteration 1**: Pop `(0, 0)`. Valid neighbors: `(1, 0)` and `(0, 1)`.
  - `(1, 0)`: `g = 1`, `h = |1-2| + |0-3| = 4`, `f = 5`.
  - `(0, 1)`: `g = 1`, `h = |0-2| + |1-3| = 4`, `f = 5`.
- **Iteration 2**: Pop `(1, 0)` (ties broken FIFO). Neighbor `(2, 0)` has `g = 2`, `h = 3`, `f = 5`.
  (Obstacle `(1, 1)` is ignored!)
- **Iteration 3**: Continue popping lowest `f` nodes. Route through bottom row goes:
  `(0,0) → (1,0) → (2,0) → (2,1) → (2,2) → (2,3)`.
  - Notice `g(2,3) = 5`, `h(2,3) = 0`, `f(2,3) = 5`.
- **Alternate top route**: `(0,0) → (0,1) → (0,2) → (0,3) → (1,3) → (2,3)` also has total cost `5`!
  Both are optimal shortest paths of cost **5**.

---

## D. G, H, and F Cost Calculation

Formula:
```text
f(n) = g(n) + h(n)
```

- **`g(n)` — Actual Cost**: How many steps we have *already taken* from Start to reach node `n`.
  - Example: Moving `(0,0) → (1,0) → (2,0)` takes 2 moves, so `g(2,0) = 2`.
- **`h(n)` — Heuristic Cost**: Estimated steps *still remaining* from `n` to Goal using Manhattan Distance.
  - Formula: `h(n) = |row1 - row2| + |col1 - col2|`
  - Example: From `(2,0)` to Goal `(2,3)`: `h = |2-2| + |0-3| = 0 + 3 = 3`.
- **`f(n)` — Total Estimated Cost**: `g(n) + h(n)`.
  - Example: `f(2,0) = 2 + 3 = 5`.

---

## E. Priority Queue (`heapq`) Explanation

If you used a regular Python list and searched for the smallest `f(n)` every time, it would take **O(N)** per step. Python's **`heapq`** maintains a **binary min-heap**, so inserting and removing the lowest-cost node takes only **O(log N)** time!

In `astar.py`, we push a 4-item tuple:
```python
heapq.heappush(open_heap, (neighbor_f, neighbor_h, counter, neighbor))
```
Why 4 items?
1. **`neighbor_f`**: Primary sort key — always pop the node with the **lowest F cost**.
2. **`neighbor_h`**: Tie-breaker — if two nodes have the same F cost, prefer the one closer to the goal (smaller H). This dramatically reduces unnecessary exploration on open grids!
3. **`counter`**: Strictly increasing integer (`0, 1, 2, ...`) — guarantees Python never tries to compare two coordinate tuples if `f` and `h` tie.
4. **`neighbor`**: The actual `(row, col)` grid coordinate.

When a better path to an already-queued node is discovered, we simply push the new entry with the smaller `f`. Later, when the older, worse entry pops out, `if current in closed_set: continue` safely ignores it!

---

## F. Path Reconstruction

We do **not** store a full copy of the path inside every queue entry (that would waste lots of memory). Instead, we store a single dictionary:
```python
came_from[neighbor] = current
```
That means: *"To reach `neighbor` cheaply, come from `current`."*

When we finally pop `goal_pos`, we trace backward:
```python
path = [goal_pos]
while current in came_from:
    current = came_from[current]
    path.append(current)
path.reverse()
```
Example:
- `came_from[(2,2)] = (1,2)`
- `came_from[(1,2)] = (1,1)`
- `came_from[(1,1)] = (0,1)`
- `came_from[(0,1)] = (0,0)`

Tracing backward gives `[(2,2), (1,2), (1,1), (0,1), (0,0)]`.
Calling `path.reverse()` produces the forward route: `[(0,0), (0,1), (1,1), (1,2), (2,2)]`.

---

## G. Flask Backend (`app.py`) Explanation

Flask turns our Python script into a local web server:
- **Page routes** (`@app.route("/")`, `/visualizer`, `/learn`, `/about`) serve the HTML pages from `templates/`.
- **API routes**:
  - `POST /api/search`: Receives `{ grid, start, goal, algorithm }` from JavaScript, validates the JSON, calls `astar_search()` (or `dijkstra_search()`), and returns the JSON result.
  - `POST /api/compare`: Calls **both** `astar_search()` and `dijkstra_search()` on the same grid and returns comparison statistics.
  - `GET /api/health`: Confirms the backend is running.

Because Flask returns HTTP `400` on invalid input (like blocked start/goal or malformed grid), the frontend displays clear error messages instead of crashing.

---

## H. Frontend (`templates/` & `static/`) Explanation

- **`static/css/style.css`**: Creates the modern dark-navy & electric-blue theme and uses CSS Grid (`grid-template-columns: repeat(35, ...)`) to lay out all `25 × 35 = 875` cells cleanly across laptop, tablet, and mobile screens.
- **`static/js/visualizer.js`**:
  - Keeps a JavaScript 2D array `grid` purely for user interaction (drawing walls, erasing, moving Start/Goal, generating presets/mazes).
  - **Does NOT perform pathfinding.**
  - When you click **Start Search**, it runs `fetch("/api/search", { method: "POST", ... })`.
  - When Python replies with `search_events` and `path`, JavaScript animates each real event: turning discovered neighbors **light blue**, popped/explored cells **yellow**, and finally drawing the shortest path in **bright blue**.
  - `node_details` lets you hover or click any colored cell to inspect the exact Python `G`, `H`, `F`, and `Parent`.

---

## I. Execution Instructions

1. Open a terminal inside the `AI-PathFinder` folder.
2. Install Flask:
   ```bash
   pip install -r requirements.txt
   ```
3. Run automated tests (optional check):
   ```bash
   python -m unittest discover -s tests -v
   ```
4. Start the web application:
   ```bash
   python app.py
   ```
5. Open your browser at **`http://127.0.0.1:5000`**.

---

## J. Viva-Voce Preparation (28 Questions & Simple Answers)

### 1. What is Artificial Intelligence?
AI is the field of computer science that builds systems capable of intelligent behavior such as reasoning, planning, learning, and solving problems like finding optimal routes.

### 2. What is the difference between uninformed and informed search?
- **Uninformed (blind) search** (e.g., BFS, DFS, Dijkstra) has no idea where the goal is and explores blindly.
- **Informed search** (e.g., A*, Greedy Best-First) uses a heuristic estimate to guide exploration toward the goal, making it much faster.

### 3. What is a heuristic function?
A heuristic function `h(n)` estimates the remaining cost from the current node `n` to the goal. It helps the algorithm choose the most promising direction first.

### 4. What is an admissible heuristic?
A heuristic that **never overestimates** the actual minimum cost to reach the goal. Admissibility guarantees that A* returns an optimal shortest path.

### 5. What is a consistent (monotonic) heuristic?
A heuristic where for every node `n` and neighbor `n'`, `h(n) <= cost(n, n') + h(n')`. Manhattan distance on a 4-direction grid is both admissible and consistent, which means once a node is popped into `closed_set`, we never need to revisit it.

### 6. Why did you choose the A* Search algorithm?
A* combines the optimality of Uniform Cost Search (`g(n)`) with the speed of Greedy Best-First Search (`h(n)`). It is complete, optimal, and explores far fewer nodes than Dijkstra on most maps.

### 7. State the evaluation function of A*.
`f(n) = g(n) + h(n)`, where:
- `g(n)` = actual cost from Start to `n`.
- `h(n)` = estimated cost from `n` to Goal.
- `f(n)` = total estimated cost of a path passing through `n`.

### 8. Explain Manhattan Distance and why it is used here.
Manhattan distance is `|x1 - x2| + |y1 - y2|` (also called taxicab or L1 distance). It is used because movement is restricted to 4 directions (Up, Down, Left, Right) without diagonals.

### 9. Can Euclidean distance be used instead of Manhattan distance?
Euclidean distance (`sqrt((x1-x2)^2 + (y1-y2)^2)`) is admissible on a 4-direction grid, but it underestimates more strongly than Manhattan distance, so A* would explore more nodes. Manhattan is tighter and better suited for 4-way movement.

### 10. What happens if `h(n) = 0` for all nodes?
A* becomes **Dijkstra's Algorithm** (Uniform Cost Search). It still guarantees the shortest path, but explores evenly in all directions without goal guidance.

### 11. What happens if `g(n) = 0` (i.e., `f(n) = h(n)`)?
A* becomes **Greedy Best-First Search**. It is fast but **not guaranteed** to find the shortest path because it ignores distance already travelled.

### 12. Is A* complete?
**Yes.** On a finite grid (or any graph with positive step costs), if a path exists, A* is guaranteed to find it.

### 13. Is A* optimal?
**Yes.** Because every step cost is `1` (> 0) and Manhattan distance is admissible and consistent, the first time A* pops the goal node from the min-heap, the path is guaranteed to have minimum possible cost.

### 14. What is the time complexity of A*?
In the worst case (poor heuristic or dead-end traps), time complexity is **O(E log V)** with a binary heap, which on a 2D grid of `N = R × C` cells (at most 4 edges per cell) simplifies to **O(N log N)**. In practice with a good heuristic, it is much faster.

### 15. What is the space complexity of A*?
**O(N)** (or **O(b^d)** in general search trees), because A* stores discovered nodes in memory inside `open_heap`, `closed_set`, `g_score`, and `came_from`.

### 16. How is the grid represented in Python?
As a 2D list of integers (`list[list[int]]`): `0` represents a walkable empty cell and `1` represents an obstacle (wall). The visualizer uses 25 rows × 35 columns (875 cells).

### 17. Which Python data structure do you use for the open list and why?
Python's built-in **`heapq`** (binary min-heap). It keeps the lowest-`f` node at index `0`, giving **O(log N)** push and pop instead of scanning the entire list in **O(N)** time.

### 18. Why is there a `closed_set` in your code?
The `closed_set` stores nodes that have already been completely expanded. It prevents infinite loops and skips duplicate older entries left in `open_heap`.

### 19. How does your algorithm handle duplicate nodes in `heapq`?
Python's `heapq` does not have a built-in decrease-key operation. When a shorter path to a neighbor is found, we push the improved `(f, h, counter, neighbor)` tuple onto the heap. When the outdated entry is popped later, `if current in closed_set: continue` ignores it.

### 20. Why do you include `counter` in the heap tuple?
If two nodes have the exact same `f` and `h` values, Python compares the third tuple element. `counter` is a unique integer (`0, 1, 2, ...`), so ties break cleanly in FIFO order without comparing coordinate tuples.

### 21. How do you reconstruct the shortest path?
By storing parent pointers in `came_from[neighbor] = current`. Once the goal is reached, we loop backward from `goal` to `start` and reverse the list.

### 22. What happens when no path exists?
The loop keeps expanding reachable cells until `open_heap` becomes empty. It returns `found = False`, `path = []`, and `total_cost = None`, and the UI alerts the user that no path exists.

### 23. How do you handle blocked start or destination cells?
`validate_inputs()` checks `grid[start_row][start_col] == 1` and `grid[goal_row][goal_col] == 1` before starting the search and returns `valid = False` with a clear error message.

### 24. How do you handle identical start and destination?
Immediately after validation, we check `if start_pos == goal_pos:` and return `found = True`, `path = [start]`, `total_cost = 0`, and `path_length = 1`.

### 25. Why did you use Flask?
Flask is a lightweight Python web framework that lets us keep the A* algorithm cleanly written in Python (`astar.py`) while presenting a modern, interactive web interface in the browser.

### 26. How does the website communicate with Python?
When the user clicks **Start Search**, JavaScript sends a `POST` request with JSON (`grid`, `start`, `goal`, `algorithm`) to `/api/search`. Flask calls `astar_search()` in Python and returns the explored events, shortest path, node costs, and timing statistics as JSON.

### 27. How do you verify your program is correct?
Using `tests/test_astar.py` (13 automated `unittest` cases). It tests empty grids, multiple obstacles, narrow passages, blocked start/goal, no-path cases, identical start/goal, invalid inputs, and verifies exact optimality against an independent BFS shortest-cost oracle.

### 28. Name some real-world applications of A*.
GPS/road navigation, autonomous mobile robots, warehouse picking robots, video game NPC pathfinding, emergency evacuation planning, and network packet routing.
