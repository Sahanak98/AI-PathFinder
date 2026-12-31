"""
astar.py - Core A* Search Algorithm Implementation (from scratch)

Project: AI PATHFINDER - Intelligent Shortest Path Navigation System
Language: Python 3

This file implements:
1. Manhattan Distance heuristic function
2. Four-directional neighbor lookup (Up, Down, Left, Right)
3. Input validation for grid, source, and destination
4. Path reconstruction using parent pointers
5. Complete A* Search Algorithm using Python's heapq priority queue
6. Optional Dijkstra's Algorithm (for performance comparison, where h(n) = 0)

Grid convention:
    0 -> Empty (walkable) cell
    1 -> Obstacle (blocked) cell

Coordinate convention:
    Each cell is represented as a tuple (row, col), starting at (0, 0) in the top-left corner.
"""

import heapq
import time


# Four allowed movement directions: (row_change, col_change, direction_name)
# Each move has a constant step cost of 1.
DIRECTIONS = [
    (-1, 0),  # Up
    (1, 0),   # Down
    (0, -1),  # Left
    (0, 1),   # Right
]


def manhattan_distance(node, goal):
    """
    Calculate the Manhattan Distance heuristic between two grid cells.

    Formula:
        h(n) = |x1 - x2| + |y1 - y2|

    Because movement is restricted to 4 directions (no diagonals),
    Manhattan distance is admissible (never overestimates the true cost)
    and consistent, guaranteeing that A* finds the optimal shortest path.
    """
    return abs(node[0] - goal[0]) + abs(node[1] - goal[1])


def is_valid_position(pos, rows, cols):
    """Return True if pos = (row, col) is inside the grid boundaries."""
    row, col = pos
    return 0 <= row < rows and 0 <= col < cols


def validate_inputs(grid, start, goal):
    """
    Validate grid structure, start coordinates, and goal coordinates.

    Returns:
        (is_valid, error_message, rows, cols, start_tuple, goal_tuple)
    """
    if not isinstance(grid, list) or len(grid) == 0:
        return False, "Grid must be a non-empty 2D list.", 0, 0, None, None

    if not isinstance(grid[0], list) or len(grid[0]) == 0:
        return False, "Grid rows must be non-empty lists.", 0, 0, None, None

    rows = len(grid)
    cols = len(grid[0])

    # Ensure every row has the same length and only contains 0 or 1.
    for r in range(rows):
        if not isinstance(grid[r], list) or len(grid[r]) != cols:
            return False, "All grid rows must have the same number of columns.", 0, 0, None, None
        for c in range(cols):
            if grid[r][c] not in (0, 1):
                return False, f"Invalid cell value at ({r}, {c}). Only 0 (empty) and 1 (obstacle) are allowed.", 0, 0, None, None

    # Validate start and goal format.
    if not isinstance(start, (list, tuple)) or len(start) != 2:
        return False, "Start position must be a pair of integers [row, col].", rows, cols, None, None
    if not isinstance(goal, (list, tuple)) or len(goal) != 2:
        return False, "Destination position must be a pair of integers [row, col].", rows, cols, None, None

    # Ensure coordinates are genuine integers (reject booleans or floats).
    if any(isinstance(v, bool) or not isinstance(v, int) for v in start):
        return False, "Start coordinates must be integers.", rows, cols, None, None
    if any(isinstance(v, bool) or not isinstance(v, int) for v in goal):
        return False, "Destination coordinates must be integers.", rows, cols, None, None

    start_pos = (start[0], start[1])
    goal_pos = (goal[0], goal[1])

    # Check grid boundaries.
    if not is_valid_position(start_pos, rows, cols):
        return False, f"Start position {start_pos} is outside the {rows}x{cols} grid.", rows, cols, start_pos, goal_pos
    if not is_valid_position(goal_pos, rows, cols):
        return False, f"Destination position {goal_pos} is outside the {rows}x{cols} grid.", rows, cols, start_pos, goal_pos

    # Check if start or goal is blocked by an obstacle.
    if grid[start_pos[0]][start_pos[1]] == 1:
        return False, f"Start position {start_pos} is blocked by an obstacle.", rows, cols, start_pos, goal_pos
    if grid[goal_pos[0]][goal_pos[1]] == 1:
        return False, f"Destination position {goal_pos} is blocked by an obstacle.", rows, cols, start_pos, goal_pos

    return True, None, rows, cols, start_pos, goal_pos


def count_obstacles(grid):
    """Count the total number of obstacle cells (value == 1) in the grid."""
    total = 0
    for row in grid:
        for cell in row:
            if cell == 1:
                total += 1
    return total


def get_neighbors(node, grid, rows, cols):
    """
    Return all valid, walkable neighboring cells (Up, Down, Left, Right).
    Obstacles (value == 1) and out-of-bounds positions are ignored.
    """
    row, col = node
    neighbors = []

    for dr, dc in DIRECTIONS:
        next_row = row + dr
        next_col = col + dc

        if is_valid_position((next_row, next_col), rows, cols):
            if grid[next_row][next_col] == 0:
                neighbors.append((next_row, next_col))

    return neighbors


def reconstruct_path(came_from, current):
    """
    Reconstruct the optimal path by tracing parent pointers backward
    from the destination node to the starting node, then reversing.
    """
    path = [current]

    while current in came_from:
        current = came_from[current]
        path.append(current)

    path.reverse()
    return [[r, c] for r, c in path]


def _build_node_details(g_score, h_score, came_from, closed_set, path_set, start, goal):
    """
    Build a JSON-serializable lookup table of G, H, F costs and parent node
    for every discovered cell so the frontend can display cell inspection details.
    """
    details = {}

    for node, g_val in g_score.items():
        h_val = h_score[node]
        f_val = g_val + h_val
        parent = came_from.get(node)

        if node == start:
            status = "start"
        elif node == goal:
            status = "goal"
        elif node in path_set:
            status = "path"
        elif node in closed_set:
            status = "explored"
        else:
            status = "open"

        key = f"{node[0]},{node[1]}"
        details[key] = {
            "row": node[0],
            "col": node[1],
            "g": g_val,
            "h": h_val,
            "f": f_val,
            "parent": [parent[0], parent[1]] if parent is not None else None,
            "status": status,
        }

    return details


def _run_search(grid, start, goal, use_heuristic=True):
    """
    Internal priority-queue search function.

    - When use_heuristic=True  -> Runs A* Search (h = Manhattan Distance).
    - When use_heuristic=False -> Runs Dijkstra's Algorithm (h = 0).

    Sharing this helper keeps both algorithms 100% consistent and makes it
    easy to see that Dijkstra is a special case of A* with zero heuristic.
    """
    algorithm_name = "A* Search" if use_heuristic else "Dijkstra's Algorithm"
    heuristic_name = "Manhattan Distance" if use_heuristic else "None (h = 0)"

    # Step 1: Validate all inputs before starting the search.
    valid, error_msg, rows, cols, start_pos, goal_pos = validate_inputs(grid, start, goal)
    if not valid:
        return {
            "valid": False,
            "found": False,
            "error": error_msg,
            "algorithm": algorithm_name,
            "heuristic": heuristic_name,
            "path": [],
            "explored_nodes": [],
            "search_events": [],
            "node_details": {},
            "total_cost": None,
            "path_length": 0,
            "explored_count": 0,
            "open_count": 0,
            "obstacle_count": count_obstacles(grid) if isinstance(grid, list) and grid and isinstance(grid[0], list) else 0,
            "rows": rows,
            "cols": cols,
            "execution_time_ms": 0.0,
            "message": error_msg,
        }

    obstacles = count_obstacles(grid)

    # Start high-resolution timer to measure real algorithm execution time.
    start_time = time.perf_counter()

    # Special case: Start and destination are the exact same cell.
    if start_pos == goal_pos:
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        single_node = [start_pos[0], start_pos[1]]
        return {
            "valid": True,
            "found": True,
            "error": None,
            "algorithm": algorithm_name,
            "heuristic": heuristic_name,
            "start": single_node,
            "goal": single_node,
            "path": [single_node],
            "explored_nodes": [single_node],
            "search_events": [
                {
                    "pos": single_node,
                    "g": 0,
                    "h": 0,
                    "f": 0,
                    "parent": None,
                    "opened": [],
                }
            ],
            "node_details": {
                f"{start_pos[0]},{start_pos[1]}": {
                    "row": start_pos[0],
                    "col": start_pos[1],
                    "g": 0,
                    "h": 0,
                    "f": 0,
                    "parent": None,
                    "status": "start",
                }
            },
            "total_cost": 0,
            "path_length": 1,
            "explored_count": 1,
            "open_count": 0,
            "obstacle_count": obstacles,
            "rows": rows,
            "cols": cols,
            "execution_time_ms": round(elapsed_ms, 4),
            "message": "Start and destination are the same cell. Total path cost is 0.",
        }

    # Step 2: Initialize data structures for A* / Dijkstra.
    open_heap = []           # Min-heap priority queue: (f, h, tie_breaker, node)
    counter = 0              # Unique tie-breaker so Python never compares tuples improperly

    came_from = {}           # Maps child_node -> parent_node for path reconstruction
    g_score = {start_pos: 0} # Best known actual cost from start to each node

    start_h = manhattan_distance(start_pos, goal_pos) if use_heuristic else 0
    h_score = {start_pos: start_h}
    f_start = g_score[start_pos] + start_h

    # Push the starting node into the priority queue.
    heapq.heappush(open_heap, (f_start, start_h, counter, start_pos))
    counter += 1

    closed_set = set()       # Nodes already completely explored (prevents duplicates)
    explored_nodes = []      # Ordered list of explored nodes [row, col]
    search_events = []       # Ordered visualization events with frontier discoveries

    found = False

    # Step 3: Main search loop — runs until goal is reached or open_heap is empty.
    while open_heap:
        # Pop the node with the lowest F cost (ties broken by lower H cost, then FIFO).
        current_f, current_h, _, current = heapq.heappop(open_heap)

        # Skip duplicate entries that were pushed earlier with a worse F cost.
        if current in closed_set:
            continue

        # Mark the current node as explored.
        closed_set.add(current)
        explored_nodes.append([current[0], current[1]])

        current_g = g_score[current]
        parent = came_from.get(current)
        newly_opened = []

        # Goal check: if we popped the destination, we have found the optimal path!
        if current == goal_pos:
            search_events.append({
                "pos": [current[0], current[1]],
                "g": current_g,
                "h": current_h,
                "f": current_f,
                "parent": [parent[0], parent[1]] if parent is not None else None,
                "opened": [],
            })
            found = True
            break

        # Step 4: Inspect all valid, walkable neighbors (Up, Down, Left, Right).
        for neighbor in get_neighbors(current, grid, rows, cols):
            if neighbor in closed_set:
                continue

            # Cost of moving from start to neighbor through current node.
            tentative_g = current_g + 1

            # Step 5: If this is a brand-new node OR a shorter path to it was found:
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g

                neighbor_h = manhattan_distance(neighbor, goal_pos) if use_heuristic else 0
                h_score[neighbor] = neighbor_h
                neighbor_f = tentative_g + neighbor_h

                heapq.heappush(open_heap, (neighbor_f, neighbor_h, counter, neighbor))
                counter += 1
                newly_opened.append([neighbor[0], neighbor[1]])

        search_events.append({
            "pos": [current[0], current[1]],
            "g": current_g,
            "h": current_h,
            "f": current_f,
            "parent": [parent[0], parent[1]] if parent is not None else None,
            "opened": newly_opened,
        })

    # Stop timer right after the search finishes.
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    # Step 6: Reconstruct path if destination was reached.
    if found:
        path = reconstruct_path(came_from, goal_pos)
        total_cost = len(path) - 1  # Each step has a cost of 1
        path_length = len(path)
        message = f"Optimal path found using {algorithm_name}! Total path cost: {total_cost}."
    else:
        path = []
        total_cost = None
        path_length = 0
        message = f"No path exists between start {start_pos} and destination {goal_pos}."

    path_set = {(r, c) for r, c in path}
    remaining_open_count = len([n for n in g_score if n not in closed_set])

    node_details = _build_node_details(
        g_score=g_score,
        h_score=h_score,
        came_from=came_from,
        closed_set=closed_set,
        path_set=path_set,
        start=start_pos,
        goal=goal_pos,
    )

    return {
        "valid": True,
        "found": found,
        "error": None,
        "algorithm": algorithm_name,
        "heuristic": heuristic_name,
        "start": [start_pos[0], start_pos[1]],
        "goal": [goal_pos[0], goal_pos[1]],
        "path": path,
        "explored_nodes": explored_nodes,
        "search_events": search_events,
        "node_details": node_details,
        "total_cost": total_cost,
        "path_length": path_length,
        "explored_count": len(explored_nodes),
        "open_count": remaining_open_count,
        "obstacle_count": obstacles,
        "rows": rows,
        "cols": cols,
        "execution_time_ms": round(elapsed_ms, 4),
        "message": message,
    }


def astar_search(grid, start, goal):
    """
    Find the optimal shortest path on a 2D grid using the A* Search Algorithm
    with the Manhattan Distance heuristic.

    Args:
        grid (list[list[int]]): 2D grid where 0 = empty cell and 1 = obstacle.
        start (tuple/list): Starting coordinate (row, col).
        goal (tuple/list): Destination coordinate (row, col).

    Returns:
        dict: Path, explored nodes, search events, node G/H/F details,
              and performance statistics.
    """
    return _run_search(grid, start, goal, use_heuristic=True)


def dijkstra_search(grid, start, goal):
    """
    Optional comparison algorithm: Dijkstra's Algorithm.
    Equivalent to A* Search with heuristic h(n) = 0.
    Guarantees the shortest path, but typically explores more nodes than A*.
    """
    return _run_search(grid, start, goal, use_heuristic=False)


if __name__ == "__main__":
    # Quick standalone console demonstration when running `python astar.py`
    sample_grid = [
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0],
        [0, 0, 0, 1, 0],
        [0, 1, 0, 0, 0],
        [0, 0, 0, 1, 0],
    ]
    sample_start = (0, 0)
    sample_goal = (4, 4)

    result = astar_search(sample_grid, sample_start, sample_goal)
    print("=== AI PATHFINDER - A* Console Demo ===")
    print(f"Found: {result['found']}")
    print(f"Optimal Path: {result['path']}")
    print(f"Total Path Cost: {result['total_cost']}")
    print(f"Explored Nodes: {result['explored_count']}")
    print(f"Execution Time: {result['execution_time_ms']} ms")
