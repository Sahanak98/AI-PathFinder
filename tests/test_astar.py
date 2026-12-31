"""
test_astar.py - Automated Unit Tests for AI PATHFINDER (astar.py)

Verifies correctness, optimality, obstacle handling, edge cases,
and input validation for the A* Search Algorithm and Dijkstra comparison.

Run with:
    python -m unittest discover -s tests -v
"""

from collections import deque
import os
import sys
import unittest

# Ensure project root is on sys.path so we can import astar.py directly.
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from astar import astar_search, dijkstra_search, manhattan_distance


def bfs_shortest_cost(grid, start, goal):
    """
    Independent BFS oracle used ONLY in tests to verify that A* returns
    the mathematically optimal shortest path cost on a 4-direction unit-cost grid.
    """
    rows, cols = len(grid), len(grid[0])
    if start == goal:
        return 0
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        (r, c), dist = queue.popleft()
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                if (nr, nc) == goal:
                    return dist + 1
                if (nr, nc) not in visited:
                    visited.add((nr, nc))
                    queue.append(((nr, nc), dist + 1))
    return None


class TestAStarPathfinder(unittest.TestCase):
    """Test suite verifying A* correctness, optimality, and edge cases."""

    def assert_valid_path(self, grid, start, goal, result):
        """Reusable assertion verifying all mandatory path invariants."""
        self.assertTrue(result["valid"], f"Expected valid input, got error: {result['error']}")
        self.assertTrue(result["found"], "Expected a path to be found.")
        path = result["path"]
        self.assertGreaterEqual(len(path), 1)
        self.assertEqual(path[0], [start[0], start[1]], "Path must begin at start.")
        self.assertEqual(path[-1], [goal[0], goal[1]], "Path must end at destination.")

        rows, cols = len(grid), len(grid[0])
        for i, (r, c) in enumerate(path):
            self.assertTrue(0 <= r < rows and 0 <= c < cols, f"Path cell {(r, c)} out of bounds.")
            self.assertEqual(grid[r][c], 0, f"Path crosses obstacle at {(r, c)}.")
            if i > 0:
                pr, pc = path[i - 1]
                step_dist = abs(r - pr) + abs(c - pc)
                self.assertEqual(step_dist, 1, f"Invalid movement from {(pr, pc)} to {(r, c)}.")

        self.assertEqual(result["total_cost"], len(path) - 1, "Total cost must equal number of steps.")
        self.assertEqual(result["path_length"], len(path), "Path length must equal number of nodes.")

        # Verify exact optimality against independent BFS shortest-cost oracle.
        expected_cost = bfs_shortest_cost(grid, start, goal)
        self.assertEqual(
            result["total_cost"],
            expected_cost,
            f"Path is not optimal! Got {result['total_cost']}, expected {expected_cost}.",
        )

        # Verify no duplicate entries in explored_nodes.
        explored_tuples = [tuple(p) for p in result["explored_nodes"]]
        self.assertEqual(len(explored_tuples), len(set(explored_tuples)), "Duplicate node explored.")

    def test_manhattan_distance(self):
        """Test Manhattan distance calculation."""
        self.assertEqual(manhattan_distance((0, 0), (0, 0)), 0)
        self.assertEqual(manhattan_distance((0, 0), (3, 4)), 7)
        self.assertEqual(manhattan_distance((5, 2), (1, 7)), 9)

    def test_01_empty_grid(self):
        """Case 1: Empty grid with no obstacles."""
        grid = [[0 for _ in range(10)] for _ in range(8)]
        start, goal = (1, 1), (6, 8)
        result = astar_search(grid, start, goal)
        self.assert_valid_path(grid, start, goal, result)
        self.assertEqual(result["total_cost"], manhattan_distance(start, goal))
        self.assertEqual(result["obstacle_count"], 0)

    def test_02_multiple_obstacles(self):
        """Case 2: Grid containing multiple obstacles requiring detours."""
        grid = [
            [0, 0, 0, 0, 0, 0, 0],
            [0, 1, 1, 1, 1, 1, 0],
            [0, 0, 0, 0, 0, 1, 0],
            [1, 1, 1, 1, 0, 1, 0],
            [0, 0, 0, 0, 0, 0, 0],
        ]
        start, goal = (0, 0), (4, 0)
        result = astar_search(grid, start, goal)
        self.assert_valid_path(grid, start, goal, result)
        self.assertEqual(result["obstacle_count"], 11)

    def test_03_narrow_passage(self):
        """Case 3: Wall separating start and goal with a single narrow gap."""
        grid = [
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0],  # Only passage is at (4, 2)
        ]
        start, goal = (0, 0), (0, 4)
        result = astar_search(grid, start, goal)
        self.assert_valid_path(grid, start, goal, result)
        self.assertIn([4, 2], result["path"], "Path must pass through the narrow gap (4, 2).")

    def test_04_blocked_destination(self):
        """Case 4: Destination cell itself is an obstacle."""
        grid = [
            [0, 0, 0],
            [0, 0, 0],
            [0, 0, 1],
        ]
        result = astar_search(grid, (0, 0), (2, 2))
        self.assertFalse(result["valid"])
        self.assertFalse(result["found"])
        self.assertIsNotNone(result["error"])
        self.assertIn("blocked", result["error"].lower())

    def test_05_blocked_source(self):
        """Case 4b: Source cell itself is an obstacle."""
        grid = [
            [1, 0, 0],
            [0, 0, 0],
            [0, 0, 0],
        ]
        result = astar_search(grid, (0, 0), (2, 2))
        self.assertFalse(result["valid"])
        self.assertFalse(result["found"])
        self.assertIn("blocked", result["error"].lower())

    def test_06_no_possible_path(self):
        """Case 5: Goal completely enclosed by obstacles."""
        grid = [
            [0, 0, 0, 1, 0],
            [0, 0, 0, 1, 0],
            [0, 0, 0, 1, 0],
            [1, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
        ]
        result = astar_search(grid, (0, 0), (4, 4))
        self.assertTrue(result["valid"])
        self.assertFalse(result["found"])
        self.assertEqual(result["path"], [])
        self.assertIsNone(result["total_cost"])
        self.assertEqual(result["path_length"], 0)
        self.assertGreater(result["explored_count"], 0)

    def test_07_same_source_and_destination(self):
        """Case 6: Source and destination are identical."""
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        result = astar_search(grid, (1, 1), (1, 1))
        self.assert_valid_path(grid, (1, 1), (1, 1), result)
        self.assertEqual(result["total_cost"], 0)
        self.assertEqual(result["path_length"], 1)

    def test_08_different_source_and_destination_positions(self):
        """Case 7: Reverse and diagonal-corner positions."""
        grid = [[0 for _ in range(12)] for _ in range(10)]
        pairs = [
            ((9, 11), (0, 0)),  # Bottom-right to top-left
            ((9, 0), (0, 11)),  # Bottom-left to top-right
            ((5, 2), (5, 9)),   # Horizontal
            ((1, 6), (8, 6)),   # Vertical
        ]
        for start, goal in pairs:
            result = astar_search(grid, start, goal)
            self.assert_valid_path(grid, start, goal, result)

    def test_09_standard_25x35_grid_configuration(self):
        """Case 8: Full visualizer-size 25x35 grid with winding barriers."""
        rows, cols = 25, 35
        grid = [[0 for _ in range(cols)] for _ in range(rows)]
        for r in range(0, 20):
            grid[r][10] = 1
        for r in range(5, 25):
            grid[r][22] = 1
        start, goal = (2, 2), (22, 32)
        result = astar_search(grid, start, goal)
        self.assert_valid_path(grid, start, goal, result)

        # Verify Dijkstra agrees on optimal cost and explores >= A* nodes.
        dijkstra_res = dijkstra_search(grid, start, goal)
        self.assert_valid_path(grid, start, goal, dijkstra_res)
        self.assertEqual(result["total_cost"], dijkstra_res["total_cost"])
        self.assertLessEqual(result["explored_count"], dijkstra_res["explored_count"])

    def test_10_astar_explores_fewer_nodes_than_dijkstra_open_grid(self):
        """On a 25x35 empty grid, A* with Manhattan heuristic explores strictly fewer nodes than Dijkstra."""
        grid = [[0 for _ in range(35)] for _ in range(25)]
        start, goal = (12, 5), (12, 29)
        astar_res = astar_search(grid, start, goal)
        dijk_res = dijkstra_search(grid, start, goal)
        self.assert_valid_path(grid, start, goal, astar_res)
        self.assert_valid_path(grid, start, goal, dijk_res)
        self.assertLess(astar_res["explored_count"], dijk_res["explored_count"])

    def test_11_invalid_coordinates_and_grid(self):
        """Verify invalid source, destination, and malformed grids are handled safely."""
        grid = [[0, 0], [0, 0]]
        self.assertFalse(astar_search(grid, (-1, 0), (1, 1))["valid"])
        self.assertFalse(astar_search(grid, (0, 0), (2, 0))["valid"])
        self.assertFalse(astar_search([], (0, 0), (0, 0))["valid"])
        self.assertFalse(astar_search([[0, 0], [0]], (0, 0), (0, 1))["valid"])
        self.assertFalse(astar_search([[0, 2], [0, 0]], (0, 0), (1, 1))["valid"])
        self.assertFalse(astar_search(grid, (0, True), (1, 1))["valid"])

    def test_12_node_details_and_f_equals_g_plus_h(self):
        """Verify every returned node_details entry satisfies f = g + h."""
        grid = [
            [0, 0, 0, 0],
            [0, 1, 1, 0],
            [0, 0, 0, 0],
        ]
        start, goal = (0, 0), (2, 3)
        result = astar_search(grid, start, goal)
        self.assert_valid_path(grid, start, goal, result)

        for key, info in result["node_details"].items():
            self.assertEqual(info["f"], info["g"] + info["h"], f"f != g + h for cell {key}")
            self.assertEqual(
                info["h"],
                manhattan_distance((info["row"], info["col"]), goal),
                f"Wrong heuristic value for cell {key}",
            )


if __name__ == "__main__":
    unittest.main()
