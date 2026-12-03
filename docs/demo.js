/* ============================================================================
   KaguraLinux Browser Desktop Simulator (demo.html)
   - Win95 Start Menu + Taskbar + Draggable / Focusable / Minimizable Windows
   - Playable 9x9 KaguraMines (Left click reveal, Right click flag)
   - Interactive Terminal (help, fastfetch, uname -a, apt list, whoami, clear)
   - Wallpaper Switcher inside Control Panel
   ============================================================================ */

(function () {
    "use strict";

    var desktop = document.getElementById("demo-desktop");
    if (!desktop) return;

    var startBtn = document.getElementById("demo-start-btn");
    var startMenu = document.getElementById("demo-start-menu");
    var tasksEl = document.getElementById("demo-taskbar-tasks");
    var topZ = 20;

    function tone(f, d) {
        if (window.KaguraPortal && window.KaguraPortal.playTone) {
            window.KaguraPortal.playTone(f, d);
        }
    }

    function allWindows() {
        return Array.prototype.slice.call(desktop.querySelectorAll(".win95-win"));
    }

    function refreshTaskbar() {
        if (!tasksEl) return;
        tasksEl.innerHTML = "";
        allWindows().forEach(function (w) {
            if (w.classList.contains("hidden") && w.getAttribute("data-minimized") !== "1") return;
            var btn = document.createElement("button");
            btn.type = "button";
            btn.className = "taskbar-item" + (w.classList.contains("active") && !w.classList.contains("hidden") ? " active" : "");
            var title = w.querySelector(".win95-titlebar span");
            btn.textContent = title ? title.textContent : w.id;
            btn.addEventListener("click", function () {
                if (w.classList.contains("hidden")) {
                    w.classList.remove("hidden");
                    w.setAttribute("data-minimized", "0");
                    focusWindow(w);
                } else if (w.classList.contains("active")) {
                    w.classList.add("hidden");
                    w.setAttribute("data-minimized", "1");
                } else {
                    focusWindow(w);
                }
                refreshTaskbar();
            });
            tasksEl.appendChild(btn);
        });
    }

    function focusWindow(win) {
        if (!win) return;
        allWindows().forEach(function (w) { w.classList.remove("active"); });
        topZ += 1;
        win.style.zIndex = String(topZ);
        win.classList.add("active");
        refreshTaskbar();
    }

    function openWindow(id) {
        var win = document.getElementById(id);
        if (!win) return;
        win.classList.remove("hidden");
        win.setAttribute("data-minimized", "0");
        focusWindow(win);
        if (startMenu) {
            startMenu.classList.remove("open");
            if (startBtn) startBtn.classList.remove("pressed");
        }
        tone(660, 0.05);
    }

    /* ---- Start Menu ---- */
    if (startBtn && startMenu) {
        startBtn.addEventListener("click", function (ev) {
            ev.stopPropagation();
            var opened = startMenu.classList.toggle("open");
            startBtn.classList.toggle("pressed", opened);
            tone(opened ? 740 : 520, 0.05);
        });
        document.addEventListener("click", function (ev) {
            if (!startMenu.contains(ev.target) && ev.target !== startBtn) {
                startMenu.classList.remove("open");
                startBtn.classList.remove("pressed");
            }
        });
    }

    /* ---- Open / Minimize / Close Bindings ---- */
    Array.prototype.slice.call(desktop.querySelectorAll("[data-open-win]")).forEach(function (el) {
        el.addEventListener("click", function () {
            openWindow(el.getAttribute("data-open-win"));
        });
    });

    Array.prototype.slice.call(desktop.querySelectorAll("[data-close-win]")).forEach(function (btn) {
        btn.addEventListener("click", function (ev) {
            ev.stopPropagation();
            var w = document.getElementById(btn.getAttribute("data-close-win"));
            if (w) {
                w.classList.add("hidden");
                w.setAttribute("data-minimized", "0");
                w.classList.remove("active");
                refreshTaskbar();
                tone(420, 0.05);
            }
        });
    });

    Array.prototype.slice.call(desktop.querySelectorAll("[data-min-win]")).forEach(function (btn) {
        btn.addEventListener("click", function (ev) {
            ev.stopPropagation();
            var w = document.getElementById(btn.getAttribute("data-min-win"));
            if (w) {
                w.classList.add("hidden");
                w.setAttribute("data-minimized", "1");
                w.classList.remove("active");
                refreshTaskbar();
                tone(480, 0.05);
            }
        });
    });

    /* ---- Dragging Windows inside Viewport ---- */
    allWindows().forEach(function (win) {
        var bar = win.querySelector(".win95-titlebar");
        win.addEventListener("mousedown", function () { focusWindow(win); });
        if (!bar) return;

        bar.addEventListener("mousedown", function (ev) {
            if (ev.target.tagName === "BUTTON") return;
            ev.preventDefault();
            focusWindow(win);
            var startX = ev.clientX;
            var startY = ev.clientY;
            var origLeft = win.offsetLeft;
            var origTop = win.offsetTop;

            function onMove(mv) {
                var maxX = Math.max(0, desktop.clientWidth - win.offsetWidth);
                var maxY = Math.max(0, desktop.clientHeight - win.offsetHeight - 34);
                var nl = Math.min(maxX, Math.max(0, origLeft + (mv.clientX - startX)));
                var nt = Math.min(maxY, Math.max(0, origTop + (mv.clientY - startY)));
                win.style.left = nl + "px";
                win.style.top = nt + "px";
            }

            function onUp() {
                document.removeEventListener("mousemove", onMove);
                document.removeEventListener("mouseup", onUp);
            }

            document.addEventListener("mousemove", onMove);
            document.addEventListener("mouseup", onUp);
        });
    });

    /* ---- Control Panel Wallpaper Switcher ---- */
    Array.prototype.slice.call(desktop.querySelectorAll("[data-set-wall]")).forEach(function (btn) {
        btn.addEventListener("click", function () {
            var mode = btn.getAttribute("data-set-wall");
            if (mode === "clouds") {
                desktop.style.background = '#3a6ea5 url("assets/clouds-bg.jpg") center/cover no-repeat';
            } else if (mode === "teal") {
                desktop.style.background = "#008080";
            } else {
                desktop.style.background = "linear-gradient(135deg, #0d233a, #1d4ed8)";
            }
            tone(700, 0.06);
        });
    });

    /* ---- Interactive Terminal ---- */
    var termForm = document.getElementById("term-form");
    var termInput = document.getElementById("term-input");
    var termOut = document.getElementById("term-output");
    if (termForm && termInput && termOut) {
        termForm.addEventListener("submit", function (ev) {
            ev.preventDefault();
            var cmd = termInput.value.trim();
            if (!cmd) return;
            termInput.value = "";
            tone(620, 0.04);

            if (cmd === "clear") {
                termOut.textContent = "";
                return;
            }

            var reply;
            var low = cmd.toLowerCase();
            if (low === "help") {
                reply = "Available commands: fastfetch, uname -a, whoami, apt list, ls, clear";
            } else if (low === "fastfetch" || low === "neofetch") {
                reply = "OS: KaguraLinux 1.3.2 (Osakitasann) x86_64\nDE: Xfce 4.20 + Chicago95 (Single Workspace)\nWM: Xfwm4 (Compositing OFF + KaguTurbo)\nMemory: 382 MiB / 2048 MiB\nCreator: Hamza Baybars Boyraz (Hazeyn0644)";
            } else if (low === "uname -a") {
                reply = "Linux osakitasann 6.12.0-amd64 #1 SMP Debian 13 (Trixie) x86_64 GNU/Linux";
            } else if (low === "whoami") {
                reply = "kagura";
            } else if (low === "apt list") {
                reply = "kaguralinux-base/osakitasann 1.3.2 all (KaguTurbo + Single-Workspace Lock)\nkagura-updater/osakitasann 2.1.0 all (KagUpdater — 1998 Windows Update V2 System Updater)\nkagura-store/osakitasann 2.1.0 all (KaguStore 2.1 — Application Store & App Updates)\nkagura-control/osakitasann 1.3.4 all (KaguCenter 2.0 + XML Fast-Path + KaguReg)\nkagura-wine/osakitasann 1.0.0 all (KaguWine — 1-Click .exe/.msi Bridge)\nkagura-monitor/osakitasann 1.3.0 all (KaguMon — Ctrl+Alt+Del Hardware & Stress Monitor)\nkagura-guard/osakitasann 1.3.0 all (KaguGuard — Optional inotify + SHA-256 Shield)";
            } else if (low === "ls") {
                reply = "Desktop  Documents  Downloads  KaguSearch  Pictures";
            } else {
                reply = "bash: " + cmd + ": command not found (try 'help')";
            }

            termOut.textContent += "\nkagura@osakitasann:~$ " + cmd + "\n" + reply + "\n";
            termOut.scrollTop = termOut.scrollHeight;
        });
    }

    /* ---- Playable 9x9 KaguraMines ---- */
    var gridEl = document.getElementById("mines-grid");
    var countEl = document.getElementById("mines-count");
    var statusEl = document.getElementById("mines-status");
    var resetBtn = document.getElementById("mines-reset");

    if (gridEl && resetBtn) {
        var SIZE = 9;
        var MINES = 10;
        var board = [];
        var over = false;
        var flags = 0;

        function neighbors(r, c) {
            var res = [];
            for (var dr = -1; dr <= 1; dr++) {
                for (var dc = -1; dc <= 1; dc++) {
                    if (dr === 0 && dc === 0) continue;
                    var nr = r + dr, nc = c + dc;
                    if (nr >= 0 && nr < SIZE && nc >= 0 && nc < SIZE) res.push([nr, nc]);
                }
            }
            return res;
        }

        function initMines() {
            board = [];
            over = false;
            flags = 0;
            resetBtn.textContent = ":-)";
            statusEl.textContent = "Playing";
            countEl.textContent = String(MINES).padStart(3, "0");

            for (var r = 0; r < SIZE; r++) {
                var row = [];
                for (var c = 0; c < SIZE; c++) {
                    row.push({ mine: false, open: false, flag: false, count: 0 });
                }
                board.push(row);
            }

            var placed = 0;
            while (placed < MINES) {
                var rr = Math.floor(Math.random() * SIZE);
                var cc = Math.floor(Math.random() * SIZE);
                if (!board[rr][cc].mine) {
                    board[rr][cc].mine = true;
                    placed++;
                }
            }

            for (var r2 = 0; r2 < SIZE; r2++) {
                for (var c2 = 0; c2 < SIZE; c2++) {
                    if (board[r2][c2].mine) continue;
                    board[r2][c2].count = neighbors(r2, c2).filter(function (p) {
                        return board[p[0]][p[1]].mine;
                    }).length;
                }
            }
            renderMines();
        }

        function reveal(r, c) {
            var cell = board[r][c];
            if (cell.open || cell.flag || over) return;
            cell.open = true;
            if (cell.mine) {
                over = true;
                resetBtn.textContent = "X-(";
                statusEl.textContent = "Boom!";
                tone(180, 0.2);
                for (var rr = 0; rr < SIZE; rr++) {
                    for (var cc = 0; cc < SIZE; cc++) {
                        if (board[rr][cc].mine) board[rr][cc].open = true;
                    }
                }
                return;
            }
            if (cell.count === 0) {
                neighbors(r, c).forEach(function (p) { reveal(p[0], p[1]); });
            }
            var closedSafe = 0;
            for (var r3 = 0; r3 < SIZE; r3++) {
                for (var c3 = 0; c3 < SIZE; c3++) {
                    if (!board[r3][c3].mine && !board[r3][c3].open) closedSafe++;
                }
            }
            if (closedSafe === 0) {
                over = true;
                resetBtn.textContent = "B-)";
                statusEl.textContent = "Won!";
                tone(880, 0.14);
            }
        }

        function renderMines() {
            gridEl.innerHTML = "";
            var colors = ["", "#0000ff", "#008000", "#ff0000", "#000080", "#800000", "#008080", "#000000", "#808080"];
            for (var r = 0; r < SIZE; r++) {
                for (var c = 0; c < SIZE; c++) {
                    (function (rr, cc) {
                        var cell = board[rr][cc];
                        var btn = document.createElement("button");
                        btn.type = "button";
                        btn.className = "mines-cell" + (cell.open ? " open" : "");
                        if (cell.open) {
                            if (cell.mine) {
                                btn.classList.add("mine");
                                btn.textContent = "*";
                            } else if (cell.count > 0) {
                                btn.textContent = String(cell.count);
                                btn.style.color = colors[cell.count];
                            }
                        } else if (cell.flag) {
                            btn.textContent = "F";
                            btn.style.color = "#dc2626";
                        }
                        btn.addEventListener("click", function () {
                            if (over) return;
                            tone(560, 0.03);
                            reveal(rr, cc);
                            renderMines();
                        });
                        btn.addEventListener("contextmenu", function (ev) {
                            ev.preventDefault();
                            if (over || cell.open) return;
                            cell.flag = !cell.flag;
                            flags += cell.flag ? 1 : -1;
                            countEl.textContent = String(Math.max(0, MINES - flags)).padStart(3, "0");
                            renderMines();
                        });
                        gridEl.appendChild(btn);
                    })(r, c);
                }
            }
        }

        resetBtn.addEventListener("click", function () {
            tone(700, 0.05);
            initMines();
        });
        initMines();
    }

    /* ---- Taskbar Clock ---- */
    var dClock = document.getElementById("demo-clock");
    if (dClock) {
        function syncClock() {
            var d = new Date();
            dClock.textContent = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
        }
        syncClock();
        setInterval(syncClock, 15000);
    }

    refreshTaskbar();
})();
