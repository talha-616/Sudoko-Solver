from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from sudoku.benchmark import run_all_algorithms, run_competitive_race
from sudoku.generator import DIFFICULTY_PREFILLS, make_puzzle
from sudoku.solvers import SOLVERS


CELL_SIZE = 36
PADDING = 16
APP_BG = "#e9eef3"
CARD_BG = "#f9fbfd"
CARD_BORDER = "#b7c5d6"
TITLE_FG = "#1f2d3d"
SECTION_FG = "#0d5c63"
TEXT_FG = "#243746"
ACCENT = "#0d5c63"
ACCENT_SOFT = "#dcecef"
STATUS_BG = "#d97d54"
STATUS_FG = "#fffaf7"
MUTED_FG = "#5f6f7d"
GIVEN_FG = "#1f2d3d"
SOLVED_FG = "#0d5c63"
CHART_COLORS = {
    "Backtracking": "#d97d54",
    "AC-3 + MRV": "#4584b5",
    "Forward Checking": "#4ea37b",
    "Local Search": "#8b6fb3",
}


class SudokuApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AI Sudoku Solver and Evaluator")
        self.root.geometry("1280x720")
        self.root.minsize(1180, 700)
        self.root.configure(bg=APP_BG)
        self.main_canvas = tk.Canvas(self.root, bg=APP_BG, highlightthickness=0)
        self.main_scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.main_canvas.yview)
        self.main_canvas.configure(yscrollcommand=self.main_scrollbar.set)
        self.main_scrollbar.pack(side="right", fill="y")
        self.main_canvas.pack(side="left", fill="both", expand=True)
        self.content = tk.Frame(self.main_canvas, bg=APP_BG)
        self.content_window = self.main_canvas.create_window((0, 0), window=self.content, anchor="nw")

        self.current_puzzle: list[list[int]] | None = None
        self.current_solution: list[list[int]] | None = None
        self.current_result = None
        self.current_competition = None
        self.play_job: str | None = None
        self.history_index = 0

        self.difficulty_var = tk.StringVar(value="Easy")
        self.algorithm_var = tk.StringVar(value="Backtracking")
        self.agent_one_var = tk.StringVar(value="Backtracking")
        self.agent_two_var = tk.StringVar(value="AC-3 + MRV")
        self.status_var = tk.StringVar(value="Generate a puzzle to begin.")
        self.race_summary_var = tk.StringVar(value="Pick two algorithms and run Race Mode to compare them head to head.")

        self.metric_vars = {
            "time_ms": tk.StringVar(value="-"),
            "states_explored": tk.StringVar(value="-"),
            "backtracks": tk.StringVar(value="-"),
            "optimality": tk.StringVar(value="-"),
        }

        self.content.bind("<Configure>", self._sync_scroll_region)
        self.main_canvas.bind("<Configure>", self._resize_content_width)
        self.main_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self._build_layout()
        self.generate_puzzle()

    def _build_layout(self) -> None:
        title = tk.Label(
            self.content,
            text="Multi-Level Sudoku Solver and Evaluator",
            bg=APP_BG,
            fg=TITLE_FG,
            font=("Georgia", 21, "bold"),
        )
        title.pack(pady=(12, 4))

        controls = tk.Frame(self.content, bg=APP_BG)
        controls.pack(fill="x", padx=14)

        controls.grid_columnconfigure(0, weight=1, uniform="controls")
        controls.grid_columnconfigure(1, weight=1, uniform="controls")

        cards = [self._card(controls) for _ in range(4)]
        for index, card in enumerate(cards):
            row = index // 2
            col = index % 2
            padx = (0, 8) if col == 0 else (8, 0)
            pady = (0, 8) if row == 0 else (8, 0)
            card.grid(row=row, column=col, sticky="nsew", padx=padx, pady=pady)

        self._build_puzzle_controls(cards[0])
        self._build_solver_controls(cards[1])
        self._build_race_controls(cards[2])
        self._build_metrics_card(cards[3])

        body = tk.Frame(self.content, bg=APP_BG)
        body.pack(fill="both", expand=True, padx=14, pady=12)

        left = self._card(body)
        left.pack(side="left", fill="y", expand=False)
        right = self._card(body)
        right.pack(side="left", fill="both", expand=True, padx=(14, 0))

        self._build_board(left)
        self._build_dashboard(right)

        status = tk.Label(
            self.content,
            textvariable=self.status_var,
            bg=STATUS_BG,
            fg=STATUS_FG,
            anchor="w",
            padx=12,
            pady=8,
            font=("Segoe UI", 9, "bold"),
        )
        status.pack(fill="x", padx=14, pady=(0, 12))

    def _card(self, parent: tk.Widget) -> tk.Frame:
        return tk.Frame(parent, bg=CARD_BG, bd=0, highlightbackground=CARD_BORDER, highlightthickness=2)

    def _build_puzzle_controls(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Puzzle Setup", bg=CARD_BG, fg=SECTION_FG, font=("Georgia", 13, "bold")).pack(
            anchor="w", padx=12, pady=(10, 8)
        )
        row = tk.Frame(parent, bg=CARD_BG)
        row.pack(fill="x", padx=12, pady=(0, 10))
        ttk.Label(row, text="Difficulty").pack(side="left")
        ttk.Combobox(row, textvariable=self.difficulty_var, values=list(DIFFICULTY_PREFILLS), width=12, state="readonly").pack(
            side="left", padx=10
        )
        ttk.Button(row, text="Generate", command=self.generate_puzzle).pack(side="left", padx=6)
        ttk.Button(row, text="Show Solution", command=self.show_solution).pack(side="left", padx=6)

    def _build_solver_controls(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Solver Control", bg=CARD_BG, fg=SECTION_FG, font=("Georgia", 13, "bold")).pack(
            anchor="w", padx=12, pady=(10, 8)
        )
        row = tk.Frame(parent, bg=CARD_BG)
        row.pack(fill="x", padx=12, pady=(0, 10))
        ttk.Label(row, text="Algorithm").pack(side="left")
        ttk.Combobox(row, textvariable=self.algorithm_var, values=list(SOLVERS), width=18, state="readonly").pack(
            side="left", padx=10
        )
        ttk.Button(row, text="Solve", command=self.solve_selected).pack(side="left", padx=6)
        ttk.Button(row, text="Play Steps", command=self.play_history).pack(side="left", padx=6)
        ttk.Button(row, text="Compare All", command=self.compare_all).pack(side="left", padx=6)

    def _build_race_controls(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Competitive Mode", bg=CARD_BG, fg=SECTION_FG, font=("Georgia", 13, "bold")).pack(
            anchor="w", padx=12, pady=(10, 8)
        )
        row_one = tk.Frame(parent, bg=CARD_BG)
        row_one.pack(fill="x", padx=12, pady=(0, 6))
        ttk.Label(row_one, text="Agent One").pack(side="left")
        ttk.Combobox(row_one, textvariable=self.agent_one_var, values=list(SOLVERS), width=17, state="readonly").pack(
            side="left", padx=10
        )

        row_two = tk.Frame(parent, bg=CARD_BG)
        row_two.pack(fill="x", padx=12, pady=(0, 6))
        ttk.Label(row_two, text="Agent Two").pack(side="left")
        ttk.Combobox(row_two, textvariable=self.agent_two_var, values=list(SOLVERS), width=17, state="readonly").pack(
            side="left", padx=12
        )

        row_actions = tk.Frame(parent, bg=CARD_BG)
        row_actions.pack(fill="x", padx=12, pady=(0, 10))
        ttk.Button(row_actions, text="Race Mode", command=self.run_race_mode).pack(side="left", padx=(0, 6))
        ttk.Button(row_actions, text="Show Winner", command=self.show_race_winner).pack(side="left", padx=6)

    def _build_metrics_card(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Metrics", bg=CARD_BG, fg=SECTION_FG, font=("Georgia", 13, "bold")).pack(
            anchor="w", padx=12, pady=(10, 8)
        )
        for key, label in [
            ("time_ms", "Time (ms)"),
            ("states_explored", "States"),
            ("backtracks", "Backtracks"),
            ("optimality", "Optimality"),
        ]:
            row = tk.Frame(parent, bg=CARD_BG)
            row.pack(fill="x", padx=12, pady=2)
            tk.Label(row, text=label, bg=CARD_BG, fg=TEXT_FG, width=13, anchor="w").pack(side="left")
            tk.Label(row, textvariable=self.metric_vars[key], bg=CARD_BG, fg=ACCENT, font=("Segoe UI", 9, "bold")).pack(
                side="left"
            )

    def _build_board(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Sudoku Board", bg=CARD_BG, fg=SECTION_FG, font=("Georgia", 15, "bold")).pack(
            anchor="w", padx=14, pady=(10, 8)
        )
        self.board_canvas = tk.Canvas(
            parent,
            width=CELL_SIZE * 9 + PADDING * 2,
            height=CELL_SIZE * 9 + PADDING * 2,
            bg=CARD_BG,
            highlightthickness=0,
        )
        self.board_canvas.pack(padx=8, pady=(0, 8))

    def _build_dashboard(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="Comparison Dashboard", bg=CARD_BG, fg=SECTION_FG, font=("Georgia", 15, "bold")).pack(
            anchor="w", padx=14, pady=(10, 8)
        )
        chart_frame = tk.Frame(parent, bg=CARD_BG)
        chart_frame.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        self.dashboard_canvas = tk.Canvas(chart_frame, bg=CARD_BG, highlightthickness=0)
        self.dashboard_canvas.pack(fill="both", expand=True, side="top")
        self.dashboard_scrollbar = ttk.Scrollbar(chart_frame, orient="horizontal", command=self.dashboard_canvas.xview)
        self.dashboard_scrollbar.pack(fill="x", side="bottom")
        self.dashboard_canvas.configure(xscrollcommand=self.dashboard_scrollbar.set)
        self.race_summary_label = tk.Label(
            parent,
            textvariable=self.race_summary_var,
            justify="left",
            wraplength=560,
            bg=ACCENT_SOFT,
            fg=TEXT_FG,
            anchor="w",
            padx=12,
            pady=8,
            font=("Segoe UI", 9),
        )
        self.race_summary_label.pack(fill="x", padx=10, pady=(0, 10))
        self.dashboard_canvas.create_text(22, 24, anchor="w", text="Run Compare All to visualize performance.", fill=MUTED_FG)

    def generate_puzzle(self) -> None:
        self._cancel_playback()
        difficulty = self.difficulty_var.get()
        self.current_puzzle, self.current_solution = make_puzzle(difficulty)
        self.current_result = None
        self.current_competition = None
        self._clear_metrics()
        self._draw_board(self.current_puzzle, self.current_puzzle)
        self._draw_dashboard([])
        self.race_summary_var.set("Pick two algorithms and run Race Mode to compare them head to head.")
        self.status_var.set(f"{difficulty} puzzle generated with {DIFFICULTY_PREFILLS[difficulty]} prefilled cells.")

    def solve_selected(self) -> None:
        if not self.current_puzzle:
            return
        self._cancel_playback()
        self.current_competition = None
        algorithm = self.algorithm_var.get()
        solver = SOLVERS[algorithm]
        self.current_result = solver(self.current_puzzle, record_history=True)
        self.history_index = 0
        self._draw_board(self.current_result.solution, self.current_puzzle)
        self._update_metrics(self.current_result.metrics)
        self.race_summary_var.set("Pick two algorithms and run Race Mode to compare them head to head.")
        self.status_var.set(f"{algorithm} finished. Solved: {'Yes' if self.current_result.metrics.solved else 'No'}.")

    def show_solution(self) -> None:
        if self.current_solution and self.current_puzzle:
            self._cancel_playback()
            self._draw_board(self.current_solution, self.current_puzzle)
            self.status_var.set("Reference solution displayed.")

    def play_history(self) -> None:
        if not self.current_result or not self.current_result.history:
            self.status_var.set("Solve a puzzle first to replay the solving steps.")
            return
        self._cancel_playback()
        self.history_index = 0
        self.status_var.set(f"Playing {self.current_result.algorithm} solving steps.")
        self._step_history()

    def _step_history(self) -> None:
        if not self.current_result:
            return
        if self.history_index >= len(self.current_result.history):
            self.play_job = None
            self.status_var.set(f"Replay complete for {self.current_result.algorithm}.")
            return
        state = self.current_result.history[self.history_index]
        self._draw_board(state, self.current_puzzle)
        self.history_index += 1
        self.play_job = self.root.after(120, self._step_history)

    def compare_all(self) -> None:
        if not self.current_puzzle:
            return
        self._cancel_playback()
        results = run_all_algorithms(self.current_puzzle, include_history=False)
        self._draw_dashboard(results)
        self.race_summary_var.set("Comparison dashboard shows total solve time, explored states, and backtracks for all four strategies.")
        best = min(results, key=lambda result: result.metrics.time_ms)
        self.status_var.set(f"Comparison complete. Fastest on this puzzle: {best.algorithm}.")

    def run_race_mode(self) -> None:
        if not self.current_puzzle:
            return
        if self.agent_one_var.get() == self.agent_two_var.get():
            self.status_var.set("Choose two different algorithms for competitive mode.")
            return
        self._cancel_playback()
        self.current_competition = run_competitive_race(
            self.current_puzzle,
            self.agent_one_var.get(),
            self.agent_two_var.get(),
            include_history=False,
        )
        self.current_result = self.current_competition.agent_one
        self._draw_dashboard([self.current_competition.agent_one, self.current_competition.agent_two], title="Competitive race results")
        self.race_summary_var.set(self.current_competition.reason)
        self.status_var.set(f"Race complete. Winner: {self.current_competition.winner}.")

    def show_race_winner(self) -> None:
        if not self.current_competition:
            self.status_var.set("Run Race Mode first to evaluate two AI agents.")
            return
        winner_name = self.current_competition.winner
        if winner_name == "Tie":
            winner = self.current_competition.agent_one
            self._draw_board(winner.solution, self.current_puzzle)
            self._update_metrics(winner.metrics)
            self.status_var.set("Race ended in a tie. Displaying Agent One's solution board.")
            return
        if winner_name == self.current_competition.agent_one.algorithm:
            winner = self.current_competition.agent_one
        elif winner_name == self.current_competition.agent_two.algorithm:
            winner = self.current_competition.agent_two
        else:
            winner = self.current_competition.agent_one
        self._draw_board(winner.solution, self.current_puzzle)
        self._update_metrics(winner.metrics)
        self.status_var.set(f"Displayed winning board from {winner.algorithm}.")

    def _draw_board(self, grid: list[list[int]], given_grid: list[list[int]] | None) -> None:
        canvas = self.board_canvas
        canvas.delete("all")
        canvas.create_rectangle(0, 0, CELL_SIZE * 9 + PADDING * 2, CELL_SIZE * 9 + PADDING * 2, fill=CARD_BG, outline="")

        for idx in range(10):
            width = 3 if idx % 3 == 0 else 1
            x = PADDING + idx * CELL_SIZE
            y = PADDING + idx * CELL_SIZE
            canvas.create_line(PADDING, y, PADDING + CELL_SIZE * 9, y, width=width, fill=TITLE_FG)
            canvas.create_line(x, PADDING, x, PADDING + CELL_SIZE * 9, width=width, fill=TITLE_FG)

        for row in range(9):
            for col in range(9):
                value = grid[row][col]
                if not value:
                    continue
                x = PADDING + col * CELL_SIZE + CELL_SIZE / 2
                y = PADDING + row * CELL_SIZE + CELL_SIZE / 2
                is_given = bool(given_grid and given_grid[row][col] != 0)
                color = GIVEN_FG if is_given else SOLVED_FG
                font = ("Segoe UI", 16, "bold" if is_given else "normal")
                canvas.create_text(x, y, text=str(value), fill=color, font=font)

    def _draw_dashboard(self, results, title: str = "Time comparison by algorithm") -> None:
        canvas = self.dashboard_canvas
        canvas.delete("all")
        if not results:
            canvas.create_text(22, 24, anchor="w", text="Run Compare All to visualize performance.", fill=MUTED_FG)
            canvas.configure(scrollregion=(0, 0, 640, 120))
            return

        max_time = max(result.metrics.time_ms for result in results) or 1
        left = 136
        top = 34
        bar_height = 28
        gap = 18
        canvas.create_text(20, 14, anchor="w", text=title, fill=TITLE_FG, font=("Segoe UI", 10, "bold"))

        required_width = 0
        for index, result in enumerate(results):
            y = top + index * (bar_height + gap)
            width = 380 * (result.metrics.time_ms / max_time)
            color = CHART_COLORS.get(result.algorithm, STATUS_BG)
            canvas.create_text(20, y + 14, anchor="w", text=result.algorithm, fill=TEXT_FG, font=("Segoe UI", 9, "bold"))
            canvas.create_rectangle(left, y, left + width, y + bar_height, fill=color, outline="")
            label = (
                f"{result.metrics.time_ms:.2f} ms | states {result.metrics.states_explored} "
                f"| backtracks {result.metrics.backtracks}"
            )
            label_x = left + width + 8
            canvas.create_text(label_x, y + 14, anchor="w", text=label, fill=MUTED_FG, font=("Segoe UI", 8))
            required_width = max(required_width, label_x + 300)

        required_height = top + len(results) * (bar_height + gap) + 20
        canvas.configure(scrollregion=(0, 0, max(required_width, 640), required_height))

    def _update_metrics(self, metrics) -> None:
        self.metric_vars["time_ms"].set(f"{metrics.time_ms:.2f}")
        self.metric_vars["states_explored"].set(str(metrics.states_explored))
        self.metric_vars["backtracks"].set(str(metrics.backtracks))
        self.metric_vars["optimality"].set(f"{metrics.optimality:.0f}%")

    def _clear_metrics(self) -> None:
        for variable in self.metric_vars.values():
            variable.set("-")

    def _cancel_playback(self) -> None:
        if self.play_job:
            self.root.after_cancel(self.play_job)
            self.play_job = None

    def _sync_scroll_region(self, _event=None) -> None:
        self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))

    def _resize_content_width(self, event) -> None:
        self.main_canvas.itemconfigure(self.content_window, width=event.width)

    def _on_mousewheel(self, event) -> None:
        self.main_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


def launch_app() -> None:
    root = tk.Tk()
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TButton", padding=5)
    style.configure("TCombobox", padding=3)
    style.configure("TLabel", background=CARD_BG, foreground=TEXT_FG)
    style.configure(
        "TButton",
        padding=5,
        background=ACCENT,
        foreground="#fffaf4",
        borderwidth=0,
        focusthickness=0,
    )
    style.map(
        "TButton",
        background=[("active", "#185860"), ("pressed", "#144c53")],
        foreground=[("disabled", "#eadfd2"), ("!disabled", "#fffaf4")],
    )
    style.configure(
        "TCombobox",
        padding=4,
        fieldbackground="#fffdf8",
        background=ACCENT_SOFT,
        foreground=TEXT_FG,
        arrowcolor=ACCENT,
    )
    SudokuApp(root)
    root.mainloop()
