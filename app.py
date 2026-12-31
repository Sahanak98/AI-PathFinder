"""
app.py - Flask Web Server and REST API Backend

Project: AI PATHFINDER - Intelligent Shortest Path Navigation System
Language: Python 3 + Flask

Responsibilities:
1. Serve all HTML pages (Home, Visualizer, Learn, About).
2. Expose API endpoints (/api/search and /api/compare) so the frontend
   can send grid data and receive real Python pathfinding results as JSON.
3. Validate incoming HTTP requests and return helpful error messages.

All pathfinding calculations happen strictly in Python inside astar.py.
"""

from flask import Flask, jsonify, render_template, request
from astar import astar_search, dijkstra_search


# Initialize the Flask application.
app = Flask(__name__)
app.json.sort_keys = False

# Safety limits so the server stays fast and responsive.
MAX_ROWS = 60
MAX_COLS = 80


# ---------------------------------------------------------------------------
# Website Page Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    """Render the Home page."""
    return render_template("index.html", active_page="home")


@app.route("/visualizer")
def visualizer():
    """Render the interactive A* Pathfinding Visualizer page."""
    return render_template("visualizer.html", active_page="visualizer")


@app.route("/learn")
def learn():
    """Render the Algorithm Learning page."""
    return render_template("learn.html", active_page="learn")


@app.route("/about")
def about():
    """Render the About Project page."""
    return render_template("about.html", active_page="about")


# ---------------------------------------------------------------------------
# Helper Function for API Payload Validation
# ---------------------------------------------------------------------------

def _parse_search_payload(req):
    """
    Parse and perform basic HTTP-level validation on JSON requests
    sent to /api/search and /api/compare.

    Returns:
        (data_dict, error_response_tuple_or_None)
    """
    payload = req.get_json(silent=True)

    if not isinstance(payload, dict):
        return None, (jsonify({
            "valid": False,
            "found": False,
            "error": "Request body must be a valid JSON object containing grid, start, and goal.",
        }), 400)

    if "grid" not in payload or "start" not in payload or "goal" not in payload:
        return None, (jsonify({
            "valid": False,
            "found": False,
            "error": "Missing required fields. Please include 'grid', 'start', and 'goal'.",
        }), 400)

    grid = payload["grid"]
    if isinstance(grid, list) and len(grid) > MAX_ROWS:
        return None, (jsonify({
            "valid": False,
            "found": False,
            "error": f"Grid exceeds maximum allowed height of {MAX_ROWS} rows.",
        }), 400)

    if isinstance(grid, list) and len(grid) > 0 and isinstance(grid[0], list) and len(grid[0]) > MAX_COLS:
        return None, (jsonify({
            "valid": False,
            "found": False,
            "error": f"Grid exceeds maximum allowed width of {MAX_COLS} columns.",
        }), 400)

    return payload, None


# ---------------------------------------------------------------------------
# REST API Endpoints
# ---------------------------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def api_health():
    """Simple health check endpoint to confirm the Flask backend is running."""
    return jsonify({
        "status": "ok",
        "application": "AI PATHFINDER",
        "backend": "Python Flask",
        "primary_algorithm": "A* Search (Manhattan Distance)",
    })


@app.route("/api/search", methods=["POST"])
def api_search():
    """
    Execute A* Search (default) or Dijkstra's Algorithm (optional comparison)
    on the submitted grid using Python code in astar.py.

    Expected JSON body:
        {
            "grid": [[0, 1, 0, ...], ...],
            "start": [row, col],
            "goal": [row, col],
            "algorithm": "astar"   // optional: "astar" or "dijkstra"
        }
    """
    payload, error_response = _parse_search_payload(request)
    if error_response is not None:
        return error_response

    grid = payload["grid"]
    start = payload["start"]
    goal = payload["goal"]
    algorithm = str(payload.get("algorithm", "astar")).strip().lower()

    if algorithm == "astar":
        result = astar_search(grid, start, goal)
    elif algorithm == "dijkstra":
        result = dijkstra_search(grid, start, goal)
    else:
        return jsonify({
            "valid": False,
            "found": False,
            "error": f"Unsupported algorithm '{algorithm}'. Choose 'astar' or 'dijkstra'.",
        }), 400

    status_code = 200 if result["valid"] else 400
    return jsonify(result), status_code


@app.route("/api/compare", methods=["POST"])
def api_compare():
    """
    Run BOTH A* Search and Dijkstra's Algorithm on the exact same grid
    so the user can compare explored nodes, path cost, and execution time.
    """
    payload, error_response = _parse_search_payload(request)
    if error_response is not None:
        return error_response

    grid = payload["grid"]
    start = payload["start"]
    goal = payload["goal"]

    astar_result = astar_search(grid, start, goal)
    if not astar_result["valid"]:
        return jsonify(astar_result), 400

    dijkstra_result = dijkstra_search(grid, start, goal)

    nodes_saved = dijkstra_result["explored_count"] - astar_result["explored_count"]
    if dijkstra_result["explored_count"] > 0:
        reduction_percent = round((nodes_saved / dijkstra_result["explored_count"]) * 100.0, 2)
    else:
        reduction_percent = 0.0

    return jsonify({
        "valid": True,
        "astar": astar_result,
        "dijkstra": dijkstra_result,
        "comparison": {
            "nodes_saved_by_astar": nodes_saved,
            "exploration_reduction_percent": reduction_percent,
            "same_optimal_cost": astar_result["total_cost"] == dijkstra_result["total_cost"],
        },
    }), 200


# ---------------------------------------------------------------------------
# Error Handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def page_not_found(_error):
    """Handle unknown routes cleanly."""
    if request.path.startswith("/api/"):
        return jsonify({"valid": False, "error": "API endpoint not found."}), 404
    return render_template("index.html", active_page="home"), 404


@app.errorhandler(500)
def internal_server_error(_error):
    """Handle unexpected server errors safely."""
    if request.path.startswith("/api/"):
        return jsonify({"valid": False, "error": "An internal server error occurred."}), 500
    return render_template("index.html", active_page="home"), 500


if __name__ == "__main__":
    print("==============================================")
    print("  AI PATHFINDER - Flask Server Starting")
    print("  Open: http://127.0.0.1:5000")
    print("==============================================")
    app.run(host="127.0.0.1", port=5000, debug=True)
