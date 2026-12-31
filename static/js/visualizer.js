/**
 * visualizer.js - Interactive 25x35 Grid & Playback Controller
 * Project: AI PATHFINDER
 *
 * IMPORTANT:
 * This file does NOT implement A*!
 * It sends the grid, start, and goal to the Python Flask backend (/api/search),
 * then animates the real search trace returned by astar.py.
 */

document.addEventListener("DOMContentLoaded", () => {
    const ROWS = 25;
    const COLS = 35;

    const DEFAULT_START = [12, 6];
    const DEFAULT_GOAL = [12, 28];

    // Speed slider level -> delay in milliseconds per explored step.
    const SPEED_MAP = {
        1: { label: "Slow", delay: 95 },
        2: { label: "Steady", delay: 45 },
        3: { label: "Medium", delay: 20 },
        4: { label: "Fast", delay: 7 },
        5: { label: "Instant", delay: 0 },
    };

    // Core grid state (0 = empty, 1 = obstacle).
    let grid = [];
    let startPos = [...DEFAULT_START];
    let goalPos = [...DEFAULT_GOAL];
    let currentMode = "wall";
    let isPointerDown = false;
    let inspectedKey = null;

    // Last search response from Python backend.
    let lastResult = null;
    let cellElements = []; // 2D array of DOM elements for fast rendering

    // Playback state.
    let animTimer = null;
    let isPlaying = false;
    let isPaused = false;
    let currentStep = 0; // Number of search_events currently applied (0..N)
    let pathShown = false;

    // DOM references.
    const gridEl = document.getElementById("pathGrid");
    const statusBanner = document.getElementById("statusBanner");
    const algorithmSelect = document.getElementById("algorithmSelect");
    const presetSelect = document.getElementById("presetSelect");
    const speedSlider = document.getElementById("speedSlider");
    const speedLabel = document.getElementById("speedLabel");

    const btnStart = document.getElementById("btnStart");
    const btnPause = document.getElementById("btnPause");
    const btnStepBack = document.getElementById("btnStepBack");
    const btnStepForward = document.getElementById("btnStepForward");
    const btnRandomObstacles = document.getElementById("btnRandomObstacles");
    const btnRandomMaze = document.getElementById("btnRandomMaze");
    const btnClear = document.getElementById("btnClear");
    const btnReset = document.getElementById("btnReset");
    const btnExportJson = document.getElementById("btnExportJson");
    const btnExportCsv = document.getElementById("btnExportCsv");

    const statFound = document.getElementById("statFound");
    const boxFound = document.getElementById("boxFound");
    const statCost = document.getElementById("statCost");
    const statLength = document.getElementById("statLength");
    const statExplored = document.getElementById("statExplored");
    const statObstacles = document.getElementById("statObstacles");
    const statTime = document.getElementById("statTime");
    const statOpen = document.getElementById("statOpen");
    const statHeuristic = document.getElementById("statHeuristic");
    const statAlgoBadge = document.getElementById("statAlgoBadge");
    const stepCounter = document.getElementById("stepCounter");
    const progressFill = document.getElementById("progressFill");

    const inspCoord = document.getElementById("inspCoord");
    const inspStatus = document.getElementById("inspStatus");
    const inspG = document.getElementById("inspG");
    const inspH = document.getElementById("inspH");
    const inspF = document.getElementById("inspF");
    const inspParent = document.getElementById("inspParent");

    // -----------------------------------------------------------------------
    // Utility Helpers
    // -----------------------------------------------------------------------

    function keyOf(r, c) {
        return `${r},${c}`;
    }

    function isSame(a, b) {
        return a[0] === b[0] && a[1] === b[1];
    }

    function setStatus(message, type = "") {
        statusBanner.className = "status-banner" + (type ? ` ${type}` : "");
        statusBanner.innerHTML = message;
    }

    function countGridObstacles() {
        let count = 0;
        for (let r = 0; r < ROWS; r++) {
            for (let c = 0; c < COLS; c++) {
                if (grid[r][c] === 1) count++;
            }
        }
        statObstacles.textContent = String(count);
        return count;
    }

    function getSpeedConfig() {
        return SPEED_MAP[Number(speedSlider.value)] || SPEED_MAP[4];
    }

    function stopAnimationTimer() {
        if (animTimer !== null) {
            clearTimeout(animTimer);
            animTimer = null;
        }
    }

    // -----------------------------------------------------------------------
    // Grid Creation & Rendering
    // -----------------------------------------------------------------------

    function createEmptyGridArray() {
        return Array.from({ length: ROWS }, () => Array(COLS).fill(0));
    }

    function buildGridDOM() {
        gridEl.innerHTML = "";
        cellElements = [];

        for (let r = 0; r < ROWS; r++) {
            const rowEls = [];
            for (let c = 0; c < COLS; c++) {
                const cell = document.createElement("div");
                cell.className = "grid-cell";
                cell.dataset.row = String(r);
                cell.dataset.col = String(c);
                cell.setAttribute("role", "gridcell");
                cell.setAttribute("aria-label", `Row ${r}, Column ${c}`);

                cell.addEventListener("pointerdown", (e) => {
                    e.preventDefault();
                    isPointerDown = true;
                    handleCellAction(r, c, true);
                });

                cell.addEventListener("pointerenter", () => {
                    if (lastResult && lastResult.node_details) {
                        const key = keyOf(r, c);
                        if (lastResult.node_details[key]) {
                            showInspectorFor(r, c);
                        }
                    }
                    if (isPointerDown && (currentMode === "wall" || currentMode === "erase")) {
                        handleCellAction(r, c, false);
                    }
                });

                gridEl.appendChild(cell);
                rowEls.push(cell);
            }
            cellElements.push(rowEls);
        }

        window.addEventListener("pointerup", () => {
            isPointerDown = false;
        });

        refreshBaseGridDisplay();
    }

    function clearSearchVisuals() {
        for (let r = 0; r < ROWS; r++) {
            for (let c = 0; c < COLS; c++) {
                const el = cellElements[r][c];
                el.classList.remove("open", "explored", "path", "inspected");
                el.textContent = "";
            }
        }
        applyStartGoalClasses();
    }

    function applyStartGoalClasses() {
        for (let r = 0; r < ROWS; r++) {
            for (let c = 0; c < COLS; c++) {
                const el = cellElements[r][c];
                el.classList.remove("start", "goal");
                if (isSame([r, c], startPos) && isSame([r, c], goalPos)) {
                    el.classList.remove("wall");
                    el.classList.add("start");
                    el.textContent = "S/G";
                } else if (isSame([r, c], startPos)) {
                    el.classList.remove("wall");
                    el.classList.add("start");
                    el.textContent = "S";
                } else if (isSame([r, c], goalPos)) {
                    el.classList.remove("wall");
                    el.classList.add("goal");
                    el.textContent = "G";
                } else {
                    el.textContent = "";
                }
            }
        }
    }

    function refreshBaseGridDisplay() {
        for (let r = 0; r < ROWS; r++) {
            for (let c = 0; c < COLS; c++) {
                const el = cellElements[r][c];
                el.className = "grid-cell";
                el.textContent = "";
                if (grid[r][c] === 1 && !isSame([r, c], startPos) && !isSame([r, c], goalPos)) {
                    el.classList.add("wall");
                }
            }
        }
        applyStartGoalClasses();
        countGridObstacles();
    }

    function invalidatePreviousSearch() {
        stopAnimationTimer();
        isPlaying = false;
        isPaused = false;
        lastResult = null;
        currentStep = 0;
        pathShown = false;
        inspectedKey = null;

        clearSearchVisuals();
        resetStatsUI();
        clearInspector();
        updatePlaybackButtons();
    }

    function handleCellAction(r, c, isInitialClick) {
        if (currentMode === "inspect") {
            const inspDetails = document.getElementById("inspectorDetails");
            if (inspDetails) inspDetails.open = true;
            showInspectorFor(r, c, true);
            return;
        }

        // Editing the grid resets any previous animation so visuals always stay accurate.
        if (lastResult || isPlaying) {
            invalidatePreviousSearch();
        }

        if (currentMode === "start") {
            if (!isSame([r, c], goalPos)) {
                grid[r][c] = 0;
                startPos = [r, c];
                refreshBaseGridDisplay();
                setStatus(`Start position moved to <strong>(${r}, ${c})</strong>.`, "");
            } else {
                setStatus("Start and Destination were set to the same cell.", "warning");
                startPos = [r, c];
                refreshBaseGridDisplay();
            }
            return;
        }

        if (currentMode === "goal") {
            grid[r][c] = 0;
            goalPos = [r, c];
            refreshBaseGridDisplay();
            setStatus(`Destination moved to <strong>(${r}, ${c})</strong>.`, "");
            return;
        }

        // Prevent overwriting start or goal when drawing/erasing walls.
        if (isSame([r, c], startPos) || isSame([r, c], goalPos)) {
            return;
        }

        if (currentMode === "wall") {
            if (grid[r][c] !== 1) {
                grid[r][c] = 1;
                cellElements[r][c].classList.add("wall");
                countGridObstacles();
            }
        } else if (currentMode === "erase") {
            if (grid[r][c] !== 0) {
                grid[r][c] = 0;
                cellElements[r][c].classList.remove("wall");
                countGridObstacles();
            }
        }

        if (isInitialClick && currentMode !== "inspect") {
            presetSelect.value = "default";
        }
    }

    // -----------------------------------------------------------------------
    // Stats & Cost Inspector UI
    // -----------------------------------------------------------------------

    function resetStatsUI() {
        statFound.textContent = "—";
        boxFound.className = "status-pill";
        statCost.textContent = "—";
        statLength.textContent = "—";
        statExplored.textContent = "—";
        statTime.textContent = "—";
        statOpen.textContent = "—";
        statHeuristic.textContent = "Manhattan";
        statAlgoBadge.textContent = "Python Backend";
        stepCounter.textContent = "0 / 0";
        progressFill.style.width = "0%";
        btnExportJson.disabled = true;
        btnExportCsv.disabled = true;
    }

    function displayResultStats(result) {
        statAlgoBadge.textContent = result.algorithm;
        statHeuristic.textContent = result.heuristic === "Manhattan Distance" ? "Manhattan" : "None (h=0)";

        if (result.found) {
            statFound.textContent = "YES";
            boxFound.className = "status-pill ok";
            statCost.textContent = String(result.total_cost);
            statLength.textContent = String(result.path_length);
        } else {
            statFound.textContent = "NO";
            boxFound.className = "status-pill no";
            statCost.textContent = "N/A";
            statLength.textContent = "0";
        }

        statExplored.textContent = String(result.explored_count);
        statObstacles.textContent = String(result.obstacle_count);
        statOpen.textContent = String(result.open_count);
        statTime.textContent = `${result.execution_time_ms.toFixed(4)} ms`;
        btnExportJson.disabled = false;
        btnExportCsv.disabled = false;
    }

    function clearInspector() {
        inspCoord.textContent = "—";
        inspStatus.textContent = "—";
        inspG.textContent = "—";
        inspH.textContent = "—";
        inspF.textContent = "—";
        inspParent.textContent = "—";
    }

    function showInspectorFor(r, c, lockHighlight = false) {
        if (inspectedKey && lockHighlight) {
            const [pr, pc] = inspectedKey.split(",").map(Number);
            if (cellElements[pr] && cellElements[pr][pc]) {
                cellElements[pr][pc].classList.remove("inspected");
            }
        }

        const key = keyOf(r, c);
        if (lockHighlight) {
            inspectedKey = key;
            cellElements[r][c].classList.add("inspected");
        }

        inspCoord.textContent = `(${r}, ${c})`;

        if (grid[r][c] === 1) {
            inspStatus.textContent = "obstacle";
            inspG.textContent = "∞";
            inspH.textContent = "—";
            inspF.textContent = "∞";
            inspParent.textContent = "None";
            return;
        }

        if (!lastResult || !lastResult.node_details || !lastResult.node_details[key]) {
            inspStatus.textContent = isSame([r, c], startPos) ? "start" : isSame([r, c], goalPos) ? "goal" : "unvisited";
            inspG.textContent = "—";
            inspH.textContent = "—";
            inspF.textContent = "—";
            inspParent.textContent = "—";
            return;
        }

        const info = lastResult.node_details[key];
        inspStatus.textContent = info.status;
        inspG.textContent = String(info.g);
        inspH.textContent = String(info.h);
        inspF.textContent = String(info.f);
        inspParent.textContent = info.parent ? `(${info.parent[0]}, ${info.parent[1]})` : "None";
    }

    function updatePlaybackButtons() {
        const hasEvents = Boolean(lastResult && lastResult.search_events && lastResult.search_events.length > 0);
        const total = hasEvents ? lastResult.search_events.length : 0;

        btnPause.disabled = !isPlaying;
        btnPause.textContent = isPaused ? "Resume" : "Pause";
        btnStepBack.disabled = !hasEvents || currentStep <= 0;
        btnStepForward.disabled = !hasEvents || (currentStep >= total && (pathShown || !lastResult.found));

        stepCounter.textContent = `${currentStep} / ${total}`;
        const pct = total > 0 ? Math.round((currentStep / total) * 100) : 0;
        progressFill.style.width = `${pct}%`;
    }

    // -----------------------------------------------------------------------
    // Animation Engine (replays exact Python search_events)
    // -----------------------------------------------------------------------

    function applyEventToGrid(event) {
        const [r, c] = event.pos;
        if (!isSame([r, c], startPos) && !isSame([r, c], goalPos)) {
            cellElements[r][c].classList.remove("open");
            cellElements[r][c].classList.add("explored");
        }

        for (const [nr, nc] of event.opened) {
            if (!isSame([nr, nc], startPos) && !isSame([nr, nc], goalPos)) {
                const nEl = cellElements[nr][nc];
                if (!nEl.classList.contains("explored")) {
                    nEl.classList.add("open");
                }
            }
        }
    }

    function renderUpToStep(targetStep, includePath = false) {
        clearSearchVisuals();
        if (!lastResult) return;

        const events = lastResult.search_events;
        const limit = Math.min(targetStep, events.length);

        for (let i = 0; i < limit; i++) {
            applyEventToGrid(events[i]);
        }

        currentStep = limit;
        pathShown = false;

        if (includePath && lastResult.found) {
            for (const [pr, pc] of lastResult.path) {
                if (!isSame([pr, pc], startPos) && !isSame([pr, pc], goalPos)) {
                    const el = cellElements[pr][pc];
                    el.classList.remove("open", "explored");
                    el.classList.add("path");
                }
            }
            pathShown = true;
        }

        if (limit > 0) {
            const latest = events[limit - 1].pos;
            showInspectorFor(latest[0], latest[1]);
        }

        updatePlaybackButtons();
    }

    function finishSearchAnimation() {
        stopAnimationTimer();
        isPlaying = false;
        isPaused = false;

        if (!lastResult) return;

        if (lastResult.found) {
            const delay = getSpeedConfig().delay;
            if (delay === 0) {
                renderUpToStep(lastResult.search_events.length, true);
                displayResultStats(lastResult);
                setStatus(`<strong>${lastResult.message}</strong> Explored ${lastResult.explored_count} nodes in ${lastResult.execution_time_ms.toFixed(4)} ms.`, "success");
            } else {
                animateFinalPath(0);
            }
        } else {
            displayResultStats(lastResult);
            setStatus(`<strong>No path exists!</strong> Explored ${lastResult.explored_count} reachable nodes in ${lastResult.execution_time_ms.toFixed(4)} ms.`, "error");
            updatePlaybackButtons();
        }
    }

    function animateFinalPath(index) {
        if (!lastResult) return;
        const path = lastResult.path;

        if (index >= path.length) {
            pathShown = true;
            displayResultStats(lastResult);
            setStatus(`<strong>${lastResult.message}</strong> Explored ${lastResult.explored_count} nodes in ${lastResult.execution_time_ms.toFixed(4)} ms.`, "success");
            updatePlaybackButtons();
            return;
        }

        const [r, c] = path[index];
        if (!isSame([r, c], startPos) && !isSame([r, c], goalPos)) {
            const el = cellElements[r][c];
            el.classList.remove("open", "explored");
            el.classList.add("path");
        }

        animTimer = setTimeout(() => animateFinalPath(index + 1), Math.max(18, Math.min(45, getSpeedConfig().delay + 12)));
    }

    function playNextStep() {
        if (!isPlaying || isPaused || !lastResult) return;

        const events = lastResult.search_events;
        const delay = getSpeedConfig().delay;

        if (delay === 0) {
            renderUpToStep(events.length, true);
            isPlaying = false;
            isPaused = false;
            displayResultStats(lastResult);
            if (lastResult.found) {
                setStatus(`<strong>${lastResult.message}</strong> Explored ${lastResult.explored_count} nodes in ${lastResult.execution_time_ms.toFixed(4)} ms.`, "success");
            } else {
                setStatus(`<strong>No path exists!</strong> Explored ${lastResult.explored_count} reachable nodes in ${lastResult.execution_time_ms.toFixed(4)} ms.`, "error");
            }
            updatePlaybackButtons();
            return;
        }

        if (currentStep >= events.length) {
            finishSearchAnimation();
            return;
        }

        applyEventToGrid(events[currentStep]);
        const pos = events[currentStep].pos;
        showInspectorFor(pos[0], pos[1]);
        currentStep++;
        updatePlaybackButtons();

        animTimer = setTimeout(playNextStep, delay);
    }

    // -----------------------------------------------------------------------
    // API Calls to Python Flask Backend
    // -----------------------------------------------------------------------

    async function runSearch() {
        invalidatePreviousSearch();
        const algorithm = algorithmSelect.value;

        setStatus(`Sending grid to Python Flask backend (<code>/api/search</code>) for <strong>A* Search</strong>...`, "running");
        btnStart.disabled = true;

        try {
            const response = await fetch("/api/search", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    grid,
                    start: startPos,
                    goal: goalPos,
                    algorithm,
                }),
            });

            const data = await response.json();

            if (!response.ok || !data.valid) {
                setStatus(`<strong>Backend Validation Error:</strong> ${data.error || "Unable to compute path."}`, "error");
                btnStart.disabled = false;
                return;
            }

            lastResult = data;
            displayResultStats(data);

            isPlaying = true;
            isPaused = false;
            currentStep = 0;
            pathShown = false;
            setStatus(`Animating real Python <strong>${data.algorithm}</strong> trace (${data.explored_count} explored nodes)...`, "running");
            updatePlaybackButtons();
            playNextStep();
        } catch (err) {
            setStatus(`<strong>Connection Error:</strong> Could not reach the Flask server. Ensure <code>python app.py</code> is running.`, "error");
        } finally {
            btnStart.disabled = false;
        }
    }

    // -----------------------------------------------------------------------
    // Presets, Random Obstacles & Recursive-Division Maze
    // -----------------------------------------------------------------------

    function generateRandomObstacles() {
        invalidatePreviousSearch();
        grid = createEmptyGridArray();
        const density = 0.27;

        for (let r = 0; r < ROWS; r++) {
            for (let c = 0; c < COLS; c++) {
                if (isSame([r, c], startPos) || isSame([r, c], goalPos)) continue;
                grid[r][c] = Math.random() < density ? 1 : 0;
            }
        }
        refreshBaseGridDisplay();
        setStatus("Random obstacle layout generated. Click <strong>Start Search</strong> to run A*.", "");
    }

    function generateRandomMaze() {
        invalidatePreviousSearch();
        grid = createEmptyGridArray();

        // Start with solid border walls.
        for (let r = 0; r < ROWS; r++) {
            grid[r][0] = 1;
            grid[r][COLS - 1] = 1;
        }
        for (let c = 0; c < COLS; c++) {
            grid[0][c] = 1;
            grid[ROWS - 1][c] = 1;
        }

        // Recursive division inside the border.
        function divide(rStart, rEnd, cStart, cEnd) {
            const height = rEnd - rStart + 1;
            const width = cEnd - cStart + 1;
            if (height < 3 || width < 3) return;

            const horizontal = height > width ? true : width > height ? false : Math.random() < 0.5;

            if (horizontal) {
                const possibleRows = [];
                for (let r = rStart + 1; r <= rEnd - 1; r += 2) possibleRows.push(r);
                if (possibleRows.length === 0) return;
                const wallRow = possibleRows[Math.floor(Math.random() * possibleRows.length)];

                const possibleGaps = [];
                for (let c = cStart; c <= cEnd; c += 2) possibleGaps.push(c);
                const gapCol = possibleGaps[Math.floor(Math.random() * possibleGaps.length)];

                for (let c = cStart; c <= cEnd; c++) {
                    if (c !== gapCol) grid[wallRow][c] = 1;
                }

                divide(rStart, wallRow - 1, cStart, cEnd);
                divide(wallRow + 1, rEnd, cStart, cEnd);
            } else {
                const possibleCols = [];
                for (let c = cStart + 1; c <= cEnd - 1; c += 2) possibleCols.push(c);
                if (possibleCols.length === 0) return;
                const wallCol = possibleCols[Math.floor(Math.random() * possibleCols.length)];

                const possibleGaps = [];
                for (let r = rStart; r <= rEnd; r += 2) possibleGaps.push(r);
                const gapRow = possibleGaps[Math.floor(Math.random() * possibleGaps.length)];

                for (let r = rStart; r <= rEnd; r++) {
                    if (r !== gapRow) grid[r][wallCol] = 1;
                }

                divide(rStart, rEnd, cStart, wallCol - 1);
                divide(rStart, rEnd, wallCol + 1, cEnd);
            }
        }

        divide(1, ROWS - 2, 1, COLS - 2);

        // Guarantee start and goal (and one immediate neighbor each) are open.
        startPos = [1, 1];
        goalPos = [ROWS - 2, COLS - 2];
        grid[startPos[0]][startPos[1]] = 0;
        grid[goalPos[0]][goalPos[1]] = 0;
        grid[1][2] = 0;
        grid[ROWS - 2][COLS - 3] = 0;

        refreshBaseGridDisplay();
        setStatus("Recursive-division maze generated. Click <strong>Start Search</strong> to solve it with A*.", "");
    }

    function applyPreset(name) {
        invalidatePreviousSearch();
        grid = createEmptyGridArray();

        if (name === "empty") {
            startPos = [...DEFAULT_START];
            goalPos = [...DEFAULT_GOAL];
            setStatus("Preset loaded: <strong>Empty Grid</strong>.", "");
        } else if (name === "narrow") {
            startPos = [12, 5];
            goalPos = [12, 29];
            for (let r = 0; r < ROWS; r++) {
                if (r !== 4) grid[r][17] = 1;
            }
            for (let c = 11; c <= 16; c++) grid[10][c] = 1;
            for (let c = 18; c <= 23; c++) grid[14][c] = 1;
            setStatus("Preset loaded: <strong>Narrow Passage</strong>.", "");
        } else if (name === "utrap") {
            startPos = [12, 8];
            goalPos = [12, 27];
            for (let r = 5; r <= 19; r++) grid[r][19] = 1;
            for (let c = 12; c <= 19; c++) {
                grid[5][c] = 1;
                grid[19][c] = 1;
            }
            setStatus("Preset loaded: <strong>U-Shape Trap</strong>.", "");
        } else if (name === "twin") {
            startPos = [4, 4];
            goalPos = [20, 30];
            for (let r = 0; r <= 18; r++) grid[r][12] = 1;
            for (let r = 6; r < ROWS; r++) grid[r][22] = 1;
            setStatus("Preset loaded: <strong>Twin Barriers</strong>.", "");
        }

        refreshBaseGridDisplay();
    }

    // -----------------------------------------------------------------------
    // Export Helpers (JSON & CSV)
    // -----------------------------------------------------------------------

    function triggerDownload(filename, content, mimeType) {
        const blob = new Blob([content], { type: mimeType });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
    }

    function exportJson() {
        if (!lastResult) return;
        const payload = {
            project: "AI PATHFINDER",
            algorithm: lastResult.algorithm,
            heuristic: lastResult.heuristic,
            grid_size: { rows: lastResult.rows, cols: lastResult.cols },
            start: lastResult.start,
            goal: lastResult.goal,
            found: lastResult.found,
            total_cost: lastResult.total_cost,
            path_length: lastResult.path_length,
            explored_count: lastResult.explored_count,
            obstacle_count: lastResult.obstacle_count,
            execution_time_ms: lastResult.execution_time_ms,
            optimal_path: lastResult.path,
        };
        triggerDownload("ai_pathfinder_results.json", JSON.stringify(payload, null, 2), "application/json");
    }

    function exportCsv() {
        if (!lastResult) return;
        const lines = [
            "Metric,Value",
            `Algorithm,"${lastResult.algorithm}"`,
            `Heuristic,"${lastResult.heuristic}"`,
            `Grid Size,"${lastResult.rows}x${lastResult.cols}"`,
            `Start,"(${lastResult.start[0]}, ${lastResult.start[1]})"`,
            `Destination,"(${lastResult.goal[0]}, ${lastResult.goal[1]})"`,
            `Path Found,${lastResult.found}`,
            `Total Path Cost,${lastResult.total_cost ?? "N/A"}`,
            `Path Length (nodes),${lastResult.path_length}`,
            `Explored Nodes,${lastResult.explored_count}`,
            `Obstacles,${lastResult.obstacle_count}`,
            `Execution Time (ms),${lastResult.execution_time_ms}`,
            "",
            "Step,Row,Col",
        ];
        lastResult.path.forEach(([r, c], idx) => {
            lines.push(`${idx},${r},${c}`);
        });
        triggerDownload("ai_pathfinder_results.csv", lines.join("\n"), "text/csv");
    }

    // -----------------------------------------------------------------------
    // Event Listeners
    // -----------------------------------------------------------------------

    document.querySelectorAll(".mode-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".mode-btn").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            currentMode = btn.dataset.mode;
        });
    });

    algorithmSelect.addEventListener("change", () => {
        statHeuristic.textContent = "Manhattan";
    });

    presetSelect.addEventListener("change", () => {
        if (presetSelect.value !== "default") {
            applyPreset(presetSelect.value);
        }
    });

    speedSlider.addEventListener("input", () => {
        speedLabel.textContent = getSpeedConfig().label;
    });

    btnStart.addEventListener("click", runSearch);

    btnPause.addEventListener("click", () => {
        if (!isPlaying) return;
        isPaused = !isPaused;
        updatePlaybackButtons();
        if (isPaused) {
            stopAnimationTimer();
            setStatus("Playback paused. Use <strong>Step &laquo;/&raquo;</strong> or click <strong>Resume</strong>.", "warning");
        } else {
            setStatus("Resuming animation...", "running");
            playNextStep();
        }
    });

    btnStepForward.addEventListener("click", () => {
        if (!lastResult) return;
        isPaused = true;
        stopAnimationTimer();
        const total = lastResult.search_events.length;
        if (currentStep < total) {
            renderUpToStep(currentStep + 1, false);
        } else if (lastResult.found && !pathShown) {
            renderUpToStep(total, true);
        }
        isPlaying = currentStep < total || (!pathShown && lastResult.found);
        updatePlaybackButtons();
    });

    btnStepBack.addEventListener("click", () => {
        if (!lastResult) return;
        isPaused = true;
        stopAnimationTimer();
        if (currentStep > 0) {
            renderUpToStep(currentStep - 1, false);
        }
        isPlaying = true;
        updatePlaybackButtons();
    });

    btnRandomObstacles.addEventListener("click", generateRandomObstacles);
    btnRandomMaze.addEventListener("click", generateRandomMaze);

    btnClear.addEventListener("click", () => {
        invalidatePreviousSearch();
        grid = createEmptyGridArray();
        presetSelect.value = "empty";
        refreshBaseGridDisplay();
        setStatus("Grid cleared. Start and Destination preserved.", "");
    });

    btnReset.addEventListener("click", () => {
        invalidatePreviousSearch();
        grid = createEmptyGridArray();
        startPos = [...DEFAULT_START];
        goalPos = [...DEFAULT_GOAL];
        algorithmSelect.value = "astar";
        presetSelect.value = "empty";
        refreshBaseGridDisplay();
        resetStatsUI();
        setStatus("Application reset to an empty 25 &times; 35 grid with Start <strong>(12, 6)</strong> and Goal <strong>(12, 28)</strong>.", "");
    });

    btnExportJson.addEventListener("click", exportJson);
    btnExportCsv.addEventListener("click", exportCsv);

    // Initialize with a clean, completely empty 25x35 grid (no obstacles)
    grid = createEmptyGridArray();
    startPos = [...DEFAULT_START];
    goalPos = [...DEFAULT_GOAL];
    speedLabel.textContent = getSpeedConfig().label;
    buildGridDOM();
    presetSelect.value = "empty";
    setStatus("Ready! Empty 25 &times; 35 grid with Start <strong>(12, 6)</strong> and Goal <strong>(12, 28)</strong>. Draw obstacles, pick a preset, or click <strong>Start Search</strong>.", "");
});
