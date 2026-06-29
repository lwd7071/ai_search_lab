import random
import tkinter as tk
from tkinter import messagebox, ttk

from .common import (
    DEFAULT_START_STATES,
    DEFAULT_GOAL_STATES,
    ALGORITHMS,
    parse_state_list,
    parse_state_tokens,
    expand_partial_start,
    is_valid_state,
    is_solvable_with_any_goal,
    compact_state,
    format_state,
    heuristic,
    nearest_goal,
    random_goal_state,
    random_start_for_goals,
    display_node_for_step,
    final_state_from_steps,
    build_run_summaries,
    to_state,
)

from .uninformed_search import (
    build_bfs_steps,
    build_dfs_steps,
    build_dls_steps,
    build_ids_steps,
    build_ucs_steps,
    build_bidirectional_steps,
)
from .informed_search import (
    build_greedy_steps,
    build_astar_steps,
    build_weighted_astar_steps,
    build_idastar_steps,
)
from .local_search import (
    build_simple_hill_steps,
    build_steepest_hill_steps,
    build_stochastic_hill_steps,
    build_simulated_annealing_steps,
    build_local_beam_steps,
    build_random_restart_steps,
)
from .complex_search import (
    build_andor_steps,
    build_no_observation_steps,
    build_partial_observation_steps,
    build_online_search_steps,
)
from .csp_search import (
    build_csp_backtracking_steps,
    build_csp_forward_checking_steps,
    build_csp_min_conflicts_steps,
    build_csp_ac3_steps,
)
from .adversarial_search import (
    build_minimax_steps,
    build_alphabeta_steps,
    build_expectimax_steps,
)


def build_steps_for_start(algorithm, start, goals, run_label):
    # 1. Uninformed
    if algorithm == "[Không thông tin] BFS":
        return build_bfs_steps(start, goals, run_label)
    if algorithm == "[Không thông tin] DFS":
        return build_dfs_steps(start, goals, run_label)
    if algorithm == "[Không thông tin] Tìm kiếm sâu hạn chế (DLS)":
        return build_dls_steps(start, goals, run_label)
    if algorithm == "[Không thông tin] Sâu dần (IDS)":
        return build_ids_steps(start, goals, run_label)
    if algorithm == "[Không thông tin] Chi phí đồng nhất (UCS)":
        return build_ucs_steps(start, goals, run_label)
    if algorithm == "[Không thông tin] Tìm kiếm hai chiều":
        return build_bidirectional_steps(start, goals, run_label)

    # 2. Informed
    if algorithm == "[Có thông tin] Tìm kiếm tham lam (Greedy)":
        return build_greedy_steps(start, goals, run_label)
    if algorithm == "[Có thông tin] Tìm kiếm A*":
        return build_astar_steps(start, goals, run_label)
    if algorithm == "[Có thông tin] Tìm kiếm A* có trọng số":
        return build_weighted_astar_steps(start, goals, run_label)
    if algorithm == "[Có thông tin] Tìm kiếm IDA*":
        return build_idastar_steps(start, goals, run_label)

    # 3. Local
    if algorithm == "[Cục bộ] Leo đồi đơn giản":
        return build_simple_hill_steps(start, goals, run_label)
    if algorithm == "[Cục bộ] Leo đồi dốc nhất":
        return build_steepest_hill_steps(start, goals, run_label)
    if algorithm == "[Cục bộ] Leo đồi ngẫu nhiên (Stochastic)":
        return build_stochastic_hill_steps(start, goals, run_label)
    if algorithm == "[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)":
        return build_simulated_annealing_steps(start, goals, run_label)
    if algorithm == "[Cục bộ] Tìm kiếm chùm cục bộ (Local Beam)":
        return build_local_beam_steps(start, goals, run_label)
    if algorithm == "[Cục bộ] Leo đồi khởi động lại ngẫu nhiên":
        return build_random_restart_steps(start, goals, run_label)

    # 4. Complex
    if algorithm == "[Môi trường phức tạp] Tìm kiếm AND-OR":
        return build_andor_steps(start, goals, run_label)
    if algorithm == "[Môi trường phức tạp] Tìm kiếm không quan sát":
        return build_no_observation_steps(start, goals, run_label)
    if algorithm == "[Môi trường phức tạp] Tìm kiếm quan sát một phần":
        return build_partial_observation_steps(start, goals, run_label)
    if algorithm == "[Môi trường phức tạp] Tìm kiếm trực tuyến (Online)":
        return build_online_search_steps(start, goals, run_label)

    # 5. CSP
    if algorithm == "[CSP] Quay lui (Backtracking)":
        return build_csp_backtracking_steps(start, goals, run_label)
    if algorithm == "[CSP] Kiểm tra phía trước (Forward Checking)":
        return build_csp_forward_checking_steps(start, goals, run_label)
    if algorithm == "[CSP] Tối thiểu mâu thuẫn (Min Conflicts)":
        return build_csp_min_conflicts_steps(start, goals, run_label)
    if algorithm == "[CSP] AC-3":
        return build_csp_ac3_steps(start, goals, run_label)

    # 6. Adversarial
    if algorithm == "[Đối kháng] Minimax":
        return build_minimax_steps(start, goals, run_label)
    if algorithm == "[Đối kháng] Cắt tỉa Alpha-Beta":
        return build_alphabeta_steps(start, goals, run_label)
    if algorithm == "[Đối kháng] Expectimax":
        return build_expectimax_steps(start, goals, run_label)

    return build_bfs_steps(start, goals, run_label)


def build_complex_steps(algorithm, starts, goals):
    run_results = []
    for index, start in enumerate(starts, start=1):
        run_label = f"Run {index}"
        steps = build_steps_for_start(algorithm, start, goals, run_label)
        if not steps:
            continue
        final_state = final_state_from_steps(steps)
        run_results.append({"label": run_label, "start": start, "steps": steps, "final_state": final_state})
    if not run_results:
        raise ValueError("Không tạo được step nào.")
    summaries = build_run_summaries(run_results, goals)
    return run_results, summaries


class ComplexSearchLabUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Search Lab (ARIN230585)")
        self.root.geometry("1380x850")
        self.root.minsize(1120, 720)

        self.colors = {
            "bg": "#eef2f7",
            "panel": "#ffffff",
            "tile": "#2563eb",
            "tile_text": "#ffffff",
            "empty": "#dbe3ec",
            "goal": "#16a34a",
            "intersection": "#9333ea",
            "text": "#111827",
            "muted": "#5b6472",
            "border": "#cbd5e1",
        }
        self.board_items = {}

        self.algorithm_var = tk.StringVar(value=ALGORITHMS[0])
        # Tốc độ: từ 100 đến 1400 (giá trị càng cao, delay càng nhỏ -> chạy càng nhanh)
        self.speed_var = tk.IntVar(value=850)
        self.steps = []
        self.step_index = 0
        self.auto_running = False
        self.current_state = DEFAULT_START_STATES[0]
        self.last_summaries = ""

        self.build_layout()
        self.update_randomized_boards([DEFAULT_START_STATES[0]], DEFAULT_GOAL_STATES, "Hãy chọn một thuật toán và bấm Chạy.")

    def build_layout(self):
        self.root.configure(bg=self.colors["bg"])
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 10), padding=8)
        style.configure("TCombobox", font=("Segoe UI", 10))

        header = tk.Frame(self.root, bg=self.colors["bg"])
        header.pack(fill="x", padx=18, pady=(14, 8))
        tk.Label(
            header,
            text="AI Search Lab",
            bg=self.colors["bg"],
            fg=self.colors["text"],
            font=("Segoe UI", 19, "bold"),
        ).pack(side="left")

        self.random_mode_var = tk.StringVar(value="Chế độ Đơn")

        controls = tk.Frame(header, bg=self.colors["bg"])
        controls.pack(side="right")
        ttk.Label(controls, text="Thuật toán").pack(side="left", padx=(0, 6))
        combo = ttk.Combobox(controls, textvariable=self.algorithm_var, values=ALGORITHMS, state="readonly", width=52)
        combo.pack(side="left", padx=(0, 8))
        
        mode_combo = ttk.Combobox(controls, textvariable=self.random_mode_var, values=["Chế độ Đơn", "Chế độ Nhiều"], state="readonly", width=12)
        mode_combo.pack(side="left", padx=(0, 8))
        
        ttk.Button(controls, text="Bắt đầu Ngẫu nhiên", command=self.randomize_start).pack(side="left", padx=3)
        ttk.Button(controls, text="Đích Ngẫu nhiên", command=self.randomize_goal).pack(side="left", padx=3)
        ttk.Button(controls, text="Ngẫu nhiên Cả hai", command=self.randomize_both).pack(side="left", padx=3)
        ttk.Button(controls, text="Chạy", command=self.run_algorithm).pack(side="left", padx=3)
        ttk.Button(controls, text="Đặt lại", command=self.reset).pack(side="left", padx=3)

        main = tk.Frame(self.root, bg=self.colors["bg"])
        main.pack(fill="both", expand=True, padx=18, pady=8)

        left = self.make_panel(main)
        left.pack(side="left", fill="y", padx=(0, 10))
        self.canvas = tk.Canvas(left, width=360, height=360, bg=self.colors["panel"], highlightthickness=0)
        self.canvas.pack(padx=14, pady=14)

        nav = tk.Frame(left, bg=self.colors["panel"])
        nav.pack(fill="x", padx=14, pady=(0, 10))
        ttk.Button(nav, text="Trước", command=self.previous_step).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(nav, text="Tiếp", command=self.next_step).pack(side="left", expand=True, fill="x", padx=3)
        self.auto_button = ttk.Button(nav, text="Chạy tự động", command=self.toggle_auto)
        self.auto_button.pack(side="left", expand=True, fill="x", padx=3)

        speed_frame = tk.Frame(left, bg=self.colors["panel"])
        speed_frame.pack(fill="x", padx=18, pady=(0, 12))
        tk.Label(speed_frame, text="Tốc độ", bg=self.colors["panel"], fg=self.colors["muted"]).pack(side="left")
        ttk.Scale(speed_frame, from_=100, to=1400, variable=self.speed_var, orient="horizontal").pack(side="left", fill="x", expand=True, padx=8)

        tk.Label(
            left,
            text="💡 Mẹo: Bạn có thể click vào 2 ô dưới đây để gõ/nhập trạng thái từ bàn phím!",
            bg=self.colors["panel"],
            fg="#0284c7",
            font=("Segoe UI", 9, "italic"),
            anchor="w",
        ).pack(fill="x", padx=14, pady=(0, 8))

        self.start_text = self.add_text_box(left, "Trạng thái bắt đầu (mỗi dòng 1 trạng thái, VD: 123/456/078)", DEFAULT_START_STATES)
        self.goal_text = self.add_text_box(left, "Trạng thái mục tiêu (mỗi dòng 1 trạng thái, VD: 123/456/780)", DEFAULT_GOAL_STATES)

        self.start_text.bind("<KeyRelease>", self.on_input_change)
        self.goal_text.bind("<KeyRelease>", self.on_input_change)

        right = self.make_panel(main)
        right.pack(side="left", fill="both", expand=True)
        info = tk.Frame(right, bg=self.colors["panel"])
        info.pack(fill="x", padx=14, pady=14)

        self.algorithm_label = self.info_row(info, "Thuật toán")
        self.run_label = self.info_row(info, "Lần chạy")
        self.start_label = self.info_row(info, "Bắt đầu")
        self.goal_label = self.info_row(info, "Đích")
        self.step_label = self.info_row(info, "Bước")
        self.node_label = self.info_row(info, "Nút")
        self.action_label = self.info_row(info, "Hành động")
        self.g_label = self.info_row(info, "g")
        self.h_label = self.info_row(info, "h")
        self.f_label = self.info_row(info, "f")
        self.extra_label = self.info_row(info, "Đo lường")
        self.status_label = self.info_row(info, "Trạng thái", is_multi=False)

        tabs = ttk.Notebook(right)
        tabs.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.children_text = self.make_text_tab(tabs, "Nút con / Láng giềng")
        self.frontier_text = self.make_text_tab(tabs, "Biên (Frontier) / Chùm")
        self.path_text = self.make_text_tab(tabs, "Đường đi")
        self.log_text = self.make_text_tab(tabs, "Nhật ký Bước")
        self.csp_text = self.make_text_tab(tabs, "Miền giá trị CSP (Domains)")
        self.runs_text = self.make_single_text_tab(tabs, "Tóm tắt Lần chạy")

    def on_input_change(self, event=None):
        try:
            starts, goals, _ = self.collect_environment()
            self.update_randomized_boards(starts, goals, "Đã cập nhật bàn cờ theo trạng thái nhập liệu.")
        except Exception:
            pass

    def make_panel(self, parent):
        return tk.Frame(parent, bg=self.colors["panel"], highlightbackground=self.colors["border"], highlightthickness=1)

    def add_text_box(self, parent, title, states):
        return self.add_raw_text_box(parent, title, "\n".join(compact_state(state) for state in states))

    def add_raw_text_box(self, parent, title, value):
        box = tk.LabelFrame(parent, text=title, bg=self.colors["panel"], fg=self.colors["text"], padx=8, pady=4)
        box.pack(fill="x", padx=14, pady=(0, 6))
        text = tk.Text(box, height=2, wrap="word", font=("Consolas", 10), bg="#f8fafc", relief="flat", padx=8, pady=4)
        text.pack(fill="x")
        text.insert("1.0", value)
        return text

    def make_text_tab(self, notebook, title):
        frame = tk.Frame(notebook, bg=self.colors["panel"])
        notebook.add(frame, text=title)
        frame.text_widgets = []
        return frame

    def make_single_text_tab(self, notebook, title):
        frame = tk.Frame(notebook, bg=self.colors["panel"])
        notebook.add(frame, text=title)
        text = tk.Text(frame, wrap="word", bg="#f8fafc", fg=self.colors["text"], relief="flat", font=("Consolas", 10), padx=10, pady=10)
        text.pack(fill="both", expand=True, padx=10, pady=10)
        text.config(state="disabled")
        return text

    def info_row(self, parent, label, is_multi=True):
        row = tk.Frame(parent, bg=self.colors["panel"])
        row.pack(fill="x", pady=1)
        tk.Label(row, text=f"{label}:", width=12, anchor="w", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 10, "bold")).pack(side="left")
        if is_multi:
            val_frame = tk.Frame(row, bg=self.colors["panel"])
            val_frame.pack(side="left", fill="x", expand=True)
            val_frame.labels = []
            return val_frame
        else:
            value = tk.Label(row, text="-", anchor="w", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10))
            value.pack(side="left", fill="x", expand=True)
            return value

    def draw_multi_boards(self, frame_data):
        n = len(frame_data)
        if n == 0:
            self.canvas.delete("all")
            self.board_items = {}
            return
        
        if not hasattr(self, 'board_items') or self.board_items.get('n') != n:
            self.canvas.delete("all")
            self.board_items = {'n': n, 'runs': []}
            spacing = 20
            board_w = min(260.0, (340.0 - spacing * (n - 1)) / n)
            gap = max(2.0, board_w * 0.05)
            size = (board_w - 2 * gap) / 3.0
            start_y = (360.0 - board_w - 70.0) / 2.0 + 25.0
            total_w = n * board_w + (n - 1) * spacing
            margin_x = (360.0 - total_w) / 2.0

            label_font_size = 12 if n == 1 else 11 if n == 2 else 10
            metric_font_size = 10 if n == 1 else 9 if n == 2 else 8

            for i in range(n):
                start_x = margin_x + i * (board_w + spacing)
                run_lbl = self.canvas.create_text(start_x + board_w/2, start_y - 20, text="", fill=self.colors["text"], font=("Segoe UI", label_font_size, "bold"))
                tiles = []
                for row in range(3):
                    row_tiles = []
                    for col in range(3):
                        x1 = start_x + col * (size + gap)
                        y1 = start_y + row * (size + gap)
                        x2 = x1 + size
                        y2 = y1 + size
                        rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill=self.colors["empty"], outline="")
                        txt = self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text="", fill=self.colors["muted"], font=("Segoe UI", max(8, int(size*0.5)), "bold"))
                        row_tiles.append((rect, txt))
                    tiles.append(row_tiles)
                self.canvas.create_rectangle(start_x - 4, start_y - 4, start_x + board_w + 4, start_y + board_w + 4, outline=self.colors["border"], width=2)
                act_lbl = self.canvas.create_text(start_x + board_w/2, start_y + board_w + 18, text="", fill=self.colors["muted"], font=("Segoe UI", metric_font_size))
                metric_lbl = self.canvas.create_text(start_x + board_w/2, start_y + board_w + 34, text="", fill=self.colors["muted"], font=("Segoe UI", metric_font_size))
                self.board_items['runs'].append({
                    'run_lbl': run_lbl,
                    'tiles': tiles,
                    'act_lbl': act_lbl,
                    'metric_lbl': metric_lbl
                })

        # Update existing items with lightning fast itemconfig to prevent canvas flicker
        for i, step in enumerate(frame_data):
            node = display_node_for_step(step)
            state = node["state"]
            is_goal = step.get("is_goal", False)
            is_intersection = step.get("is_intersection", False)
            items = self.board_items['runs'][i]
            
            self.canvas.itemconfig(items['run_lbl'], text=step.get("run_label", f"Run {i+1}"))
            for row, values in enumerate(state):
                for col, value in enumerate(values):
                    rect, txt = items['tiles'][row][col]
                    fill = self.colors["empty"] if value == 0 else self.colors["intersection"] if is_intersection else self.colors["goal"] if is_goal else self.colors["tile"]
                    text = "_" if value == 0 else str(value)
                    text_color = self.colors["muted"] if value == 0 else self.colors["tile_text"]
                    self.canvas.itemconfig(rect, fill=fill)
                    self.canvas.itemconfig(txt, text=text, fill=text_color)
                    
            action_text = self.describe_action(node)
            g_text = node.get("g", "-")
            h_text = node.get("h", "-")
            self.canvas.itemconfig(items['act_lbl'], text=f"Hành động: {action_text}")
            self.canvas.itemconfig(items['metric_lbl'], text=f"g={g_text} h={h_text}")

    def collect_environment(self):
        goals = parse_state_list(self.goal_text.get("1.0", "end"))
        if not goals:
            raise ValueError("Cần nhập ít nhất 1 goal.")
            
        algorithm = self.algorithm_var.get()
        start_lines = [line.strip() for line in self.start_text.get("1.0", "end").split("\n") if line.strip()]
        if not start_lines:
            raise ValueError("Cần nhập ít nhất 1 start state.")
            
        starts = []
        partial_starts = []
        
        if algorithm in ["[Môi trường phức tạp] Tìm kiếm không quan sát", "[Môi trường phức tạp] Tìm kiếm quan sát một phần"]:
            for line in start_lines:
                num_unknowns = line.count("?")
                if num_unknowns == 0:
                    raise ValueError(f"Thuật toán Belief-state yêu cầu dấu '?' nhưng dòng sau không có: {line}")
                if num_unknowns > 2:
                    raise ValueError(f"Chỉ cho phép tối đa 2 dấu '?' mỗi dòng. Dòng vi phạm: {line}")
                initial_belief = expand_partial_start(line, goals)
                if not initial_belief:
                    raise ValueError(f"Không tạo được belief state hợp lệ nào từ: {line}")
                starts.append(tuple(initial_belief))
            return starts, goals, []

        for line in start_lines:
            if "?" in line:
                expanded = expand_partial_start(line, goals)
                partial_starts.extend(expanded)
                for st in expanded:
                    if st not in starts:
                        starts.append(st)
            else:
                try:
                    state = parse_state_tokens(line)
                    st = to_state(state)
                    if not is_valid_state(st):
                        raise ValueError("Trạng thái phải chứa đúng các số 0..8, không trùng lặp.")
                    if st not in starts:
                        starts.append(st)
                except Exception:
                    pass

        starts = [state for state in starts if is_solvable_with_any_goal(state, goals)]
        if not starts:
            raise ValueError("Không có start hợp lệ/solvable với tập goal.")
        if len(starts) > 3:
            raise ValueError("Chỉ hỗ trợ hiển thị tối đa 3 Run song song. Vui lòng giảm bớt Start states.")
        return starts, goals, partial_starts

    def replace_text(self, widget, value):
        widget.delete("1.0", "end")
        widget.insert("1.0", value)

    def update_randomized_boards(self, starts, goals, status):
        self.stop_auto()
        self.steps = []
        self.step_index = 0
        
        algorithm = self.algorithm_var.get()
        is_belief = algorithm in ["[Môi trường phức tạp] Tìm kiếm không quan sát", "[Môi trường phức tạp] Tìm kiếm quan sát một phần"]
        
        display_states = []
        for item in starts:
            if is_belief:
                display_states.append(item[0])
            else:
                display_states.append(item)
                
        mock_steps = []
        runs_steps = []
        for i, state in enumerate(display_states, start=1):
            h_val = heuristic(state, goals)
            mock_step = {
                "run_label": f"Run {i}",
                "is_goal": state in set(goals),
                "nearest_goal": nearest_goal(state, goals),
                "children": [],
                "path": [],
                "expanded": {
                    "state": state,
                    "name": "-",
                    "g": 0,
                    "h": h_val,
                    "f": h_val,
                    "parent": None,
                    "action": None
                },
                "metrics": {}
            }
            mock_steps.append(mock_step)
            runs_steps.append([mock_step])
            
        self.runs_steps = runs_steps
        self.draw_multi_boards(mock_steps)
        
        n_runs = len(display_states)
        for val_frame in [self.algorithm_label, self.run_label, self.start_label, self.goal_label, self.step_label, self.node_label, self.action_label, self.g_label, self.h_label, self.f_label, self.extra_label]:
            for widget in val_frame.winfo_children():
                widget.destroy()
            val_frame.labels = []
            for _ in range(n_runs):
                lbl = tk.Label(val_frame, text="-", anchor="w", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10))
                lbl.pack(side="left", fill="x", expand=True)
                val_frame.labels.append(lbl)

        for tab_frame in [self.children_text, self.frontier_text, self.path_text, self.log_text, self.csp_text]:
            for widget in tab_frame.winfo_children():
                widget.destroy()
            tab_frame.text_widgets = []
            for _ in range(n_runs):
                text = tk.Text(tab_frame, wrap="word", bg="#f8fafc", fg=self.colors["text"], relief="flat", font=("Consolas", 10), padx=5, pady=5)
                text.pack(side="left", fill="both", expand=True, padx=2, pady=2)
                text.config(state="disabled")
                tab_frame.text_widgets.append(text)

        self.reset_info()
        self.status_label.config(text=status)
        self.last_summaries = ""
        self.set_text(self.runs_text, "")

    def read_goals_or_generate_one(self, rng):
        try:
            goals = parse_state_list(self.goal_text.get("1.0", "end"))
        except ValueError:
            goals = []
        if goals:
            return goals
        goal = random_goal_state(rng)
        self.replace_text(self.goal_text, compact_state(goal))
        return [goal]

    def generate_random_starts_string(self, rng, goals, count):
        algorithm = self.algorithm_var.get()
        is_belief = algorithm in ["[Môi trường phức tạp] Tìm kiếm không quan sát", "[Môi trường phức tạp] Tìm kiếm quan sát một phần"]
        strings = []
        for _ in range(count):
            start = random_start_for_goals(rng, goals)
            s_str = compact_state(start)
            if is_belief:
                s_chars = list(s_str.replace("/", ""))
                candidates = [i for i, c in enumerate(s_chars) if c != "0"]
                num_q = rng.choice([1, 2])
                replace_indices = rng.sample(candidates, num_q)
                for idx in replace_indices:
                    s_chars[idx] = "?"
                s_str = f"{s_chars[0]}{s_chars[1]}{s_chars[2]}/{s_chars[3]}{s_chars[4]}{s_chars[5]}/{s_chars[6]}{s_chars[7]}{s_chars[8]}"
            strings.append(s_str)
        return "\n".join(strings)

    def randomize_start(self):
        rng = random.Random()
        goals = self.read_goals_or_generate_one(rng)
        count = 2 if self.random_mode_var.get() == "Chế độ Nhiều" else 1
        starts_str = self.generate_random_starts_string(rng, goals, count)
        self.replace_text(self.start_text, starts_str)
        try:
            starts, _, _ = self.collect_environment()
            self.update_randomized_boards(starts, goals, f"Đã tạo trạng thái bắt đầu ngẫu nhiên ({count} dòng).")
        except Exception:
            pass

    def randomize_goal(self):
        rng = random.Random()
        count = 3 if self.random_mode_var.get() == "Chế độ Nhiều" else 1
        goals = [random_goal_state(rng) for _ in range(count)]
        self.replace_text(self.goal_text, "\n".join(compact_state(g) for g in goals))
        start_count = 2 if self.random_mode_var.get() == "Chế độ Nhiều" else 1
        starts_str = self.generate_random_starts_string(rng, goals, start_count)
        self.replace_text(self.start_text, starts_str)
        try:
            starts, _, _ = self.collect_environment()
            self.update_randomized_boards(starts, goals, f"Đã tạo trạng thái đích ngẫu nhiên ({count} dòng).")
        except Exception:
            pass

    def randomize_both(self):
        self.randomize_goal()

    def run_algorithm(self):
        self.stop_auto()
        try:
            starts, goals, partial_starts = self.collect_environment()
            run_results, summaries = build_complex_steps(self.algorithm_var.get(), starts, goals)
        except Exception as exc:
            messagebox.showerror("Input error", str(exc))
            return

        all_runs_steps = [res["steps"] for res in run_results]
        self.runs_steps = all_runs_steps
        max_steps = max((len(steps) for steps in all_runs_steps), default=0)
        self.steps = []
        for i in range(max_steps):
            frame = []
            for steps in all_runs_steps:
                idx = min(i, len(steps) - 1)
                frame.append(steps[idx])
            self.steps.append(frame)

        n_runs = len(run_results)
        for val_frame in [self.algorithm_label, self.run_label, self.start_label, self.goal_label, self.step_label, self.node_label, self.action_label, self.g_label, self.h_label, self.f_label, self.extra_label]:
            for widget in val_frame.winfo_children():
                widget.destroy()
            val_frame.labels = []
            for _ in range(n_runs):
                lbl = tk.Label(val_frame, text="-", anchor="w", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10))
                lbl.pack(side="left", fill="x", expand=True)
                val_frame.labels.append(lbl)

        for tab_frame in [self.children_text, self.frontier_text, self.path_text, self.log_text, self.csp_text]:
            for widget in tab_frame.winfo_children():
                widget.destroy()
            tab_frame.text_widgets = []
            for _ in range(n_runs):
                text = tk.Text(tab_frame, wrap="word", bg="#f8fafc", fg=self.colors["text"], relief="flat", font=("Consolas", 10), padx=5, pady=5)
                text.pack(side="left", fill="both", expand=True, padx=2, pady=2)
                text.config(state="disabled")
                tab_frame.text_widgets.append(text)

        self.step_index = 0
        if self.steps:
            self.last_summaries = "\n".join(summaries + [f"Số ứng viên belief được dùng: {len(partial_starts)}"])
            self.show_step(0)
        else:
            self.status_label.config(text="Không tạo được bước nào.")

    def show_step(self, index):
        if not self.steps:
            return
        self.step_index = max(0, min(index, len(self.steps) - 1))
        frame_data = self.steps[self.step_index]
        self.draw_multi_boards(frame_data)
        
        for i, step in enumerate(frame_data):
            run_steps = self.runs_steps[i] if i < len(self.runs_steps) else [step]
            actual_step_idx = min(self.step_index, len(run_steps) - 1)
            actual_step = run_steps[actual_step_idx]
            
            node = display_node_for_step(actual_step)
            metrics = actual_step.get("metrics", {})
            self.algorithm_label.labels[i].config(text=actual_step.get("algorithm", "-"))
            self.run_label.labels[i].config(text=actual_step.get("run_label", "-"))
            self.start_label.labels[i].config(text=compact_state(actual_step.get("start_state", [])))
            self.goal_label.labels[i].config(text=compact_state(actual_step.get("nearest_goal", [])))
            
            status_suffix = ""
            if actual_step_idx == len(run_steps) - 1:
                if actual_step.get("is_goal", False):
                    status_suffix = " (Đích)"
                elif actual_step.get("stopped", False):
                    status_suffix = " (Kết thúc/Bế tắc)"
            
            self.step_label.labels[i].config(text=f"{actual_step_idx + 1}/{len(run_steps)}{status_suffix}")
            self.node_label.labels[i].config(text=node.get("name", "-"))
            self.action_label.labels[i].config(text=self.describe_action(node))
            self.g_label.labels[i].config(text=str(node.get("g", "-")))
            self.h_label.labels[i].config(text=str(node.get("h", "-")))
            self.f_label.labels[i].config(text=str(node.get("f", "-")))
            
            explored_count = len(actual_step.get("explored", []))
            base_metrics = f"Explored={explored_count}"
            metrics_str = f"{base_metrics}, " + ", ".join(f"{k}={v}" for k, v in metrics.items()) if metrics else base_metrics
            self.extra_label.labels[i].config(text=metrics_str)

            if i < len(self.children_text.text_widgets):
                self.children_text.text_widgets[i].config(state="normal")
                self.children_text.text_widgets[i].delete("1.0", "end")
                self.children_text.text_widgets[i].insert("1.0", self.format_children(actual_step))
                self.children_text.text_widgets[i].config(state="disabled")
                
                self.frontier_text.text_widgets[i].config(state="normal")
                self.frontier_text.text_widgets[i].delete("1.0", "end")
                self.frontier_text.text_widgets[i].insert("1.0", self.format_frontier(actual_step))
                self.frontier_text.text_widgets[i].config(state="disabled")
                
                self.path_text.text_widgets[i].config(state="normal")
                self.path_text.text_widgets[i].delete("1.0", "end")
                self.path_text.text_widgets[i].insert("1.0", self.format_path(actual_step.get("path", [])))
                self.path_text.text_widgets[i].config(state="disabled")
                
                self.log_text.text_widgets[i].config(state="normal")
                self.log_text.text_widgets[i].delete("1.0", "end")
                self.log_text.text_widgets[i].insert("1.0", self.format_log(i))
                self.log_text.text_widgets[i].config(state="disabled")
                
                self.csp_text.text_widgets[i].config(state="normal")
                self.csp_text.text_widgets[i].delete("1.0", "end")
                self.csp_text.text_widgets[i].insert("1.0", self.format_csp_domains(actual_step))
                self.csp_text.text_widgets[i].config(state="disabled")

        runs_log_lines = [self.last_summaries] if hasattr(self, 'last_summaries') and self.last_summaries else []
        for i, step in enumerate(frame_data):
            run_steps = self.runs_steps[i] if i < len(self.runs_steps) else [step]
            actual_step_idx = min(self.step_index, len(run_steps) - 1)
            actual_step = run_steps[actual_step_idx]
            runs = actual_step.get("runs", [])
            if runs:
                runs_log_lines.append(f"\n--- Chi tiết Khởi động lại (Restart Log) - {actual_step.get('run_label', f'Run {i+1}')} ---")
                runs_log_lines.extend(runs)
        if runs_log_lines:
            self.set_text(self.runs_text, "\n".join(runs_log_lines))

        self.status_label.config(text=f"Đang hiển thị khung hình {self.step_index + 1}/{len(self.steps)}.")

    def describe_action(self, node):
        if node.get("parent") is None:
            return "BẮT ĐẦU"
        return f"{node['parent']} --{node['action']}--> {node['name']}"

    def format_children(self, step):
        items = step.get("neighbors") or step.get("children")
        if not items:
            return "Không có nút con/láng giềng nào được tạo."
        lines = [f"Đã duyệt: {step['expanded']['name']} | h={step['expanded']['h']}", ""]
        for index, item in enumerate(items, start=1):
            if "source" in item:
                lines.append(f"{index}. từ={item['source']} | hành động={item['action']} | h={item['h']} | {item['status']}")
                lines.append(format_state(item["state"]))
            else:
                lines.append(f"{index}. {item['name']} | hành động={item['action']} | g={item['g']} | h={item['h']} | f={item['f']}")
                lines.append(format_state(item["state"]))
            lines.append("")
        return "\n".join(lines)

    def format_frontier(self, step):
        if step.get("algorithm") == "[Không thông tin] Tìm kiếm hai chiều":
            fwd_nodes = step.get("frontier", [])
            bwd_nodes = step.get("frontier_backward", [])
            if not fwd_nodes and not bwd_nodes:
                return "Không có nút nào trong biên tiến hoặc lùi."
            lines = []
            if fwd_nodes:
                lines.append("Tập biên Tiến (Forward Frontier):")
                for node in fwd_nodes[:60]:
                    lines.append(f"{node['name']} | g={node['g']} | h={node['h']} | f={node['f']} | {compact_state(node['state'])}")
                if len(fwd_nodes) > 60:
                    lines.append(f"... và {len(fwd_nodes) - 60} nút tiến khác")
                lines.append("")
            if bwd_nodes:
                lines.append("Tập biên Lùi (Backward Frontier):")
                for node in bwd_nodes[:60]:
                    lines.append(f"{node['name']} | g={node['g']} | h={node['h']} | f={node['f']} | {compact_state(node['state'])}")
                if len(bwd_nodes) > 60:
                    lines.append(f"... và {len(bwd_nodes) - 60} nút lùi khác")
            return "\n".join(lines)
        else:
            nodes = step.get("frontier")
            if not nodes:
                return "Không có nút nào trong biên/chùm."
            header = "Tập chùm (Beam):" if step.get("beam") else "Tập biên (Frontier):"
            lines = [header]
            for node in nodes[:120]:
                lines.append(f"{node['name']} | g={node['g']} | h={node['h']} | f={node['f']} | {compact_state(node['state'])}")
            if len(nodes) > 120:
                lines.append(f"... và {len(nodes) - 120} nút khác")
            return "\n".join(lines)

    def format_csp_domains(self, step):
        algo = step.get("algorithm", "")
        if not algo.startswith("[CSP]"):
            return "Tab này chỉ dành cho các thuật toán Hài lòng Ràng buộc (CSP)."
        
        metrics = step.get("metrics", {})
        assignment = metrics.get("assignment", [])
        domains = metrics.get("domains", [])
        conflicts = metrics.get("conflicts", None)
        
        lines = [f"--- BẢNG THEO DÕI MIỀN GIÁ TRỊ (CSP DOMAINS) ---", f"Thuật toán: {algo}", ""]
        
        if algo == "[CSP] Tối thiểu mâu thuẫn (Min Conflicts)":
            lines.append(f"Chuỗi gán hiện tại (Assignment): {assignment}")
            lines.append(f"Số xung đột (Conflicts): {conflicts}")
            lines.append("")
            lines.append("Trạng thái bàn cờ đạt được qua từng bước gán:")
            path = step.get("path", [])
            for idx, node in enumerate(path):
                lines.append(f"Bước {idx}: {node['action']} -> {compact_state(node['state'])}")
            return "\n".join(lines)
            
        lines.append(f"Chuỗi đã gán (Assignment): {assignment}")
        lines.append(f"Số biến đã gán: {metrics.get('assigned', 0)}/15 | Số biến còn lại: {metrics.get('rem', 0)}")
        if metrics.get("pruned"):
            lines.append("⚠️ TRẠNG THÁI NÀY ĐÃ BỊ TỈA (PRUNED) DO VI PHẠM RÀNG BUỘC HEURISTIC!")
        if metrics.get("arc_consistent"):
            lines.append("✅ Đạt chuẩn Nhất quán cung (Arc Consistent).")
        lines.append("")
        
        lines.append("+-------+-------------------+---------------------------------------+")
        lines.append("| Biến  | Trạng thái Gán    | Miền giá trị D (Domain)               |")
        lines.append("+-------+-------------------+---------------------------------------+")
        
        for i in range(15):
            var_name = f"X_{i+1:<2}"
            if i < len(assignment):
                val = str(assignment[i])
                status = f"Đã gán: {val:<8}"
                dom_str = f"[{val}] (Đã chốt)"
            else:
                status = "Chưa gán          "
                if domains and i < len(domains):
                    dom = domains[i]
                    dom_str = f"{dom}" if dom else "[] (Miền rỗng -> Bế tắc!)"
                else:
                    if metrics.get("pruned") and i == len(assignment):
                        dom_str = "[] (Bị tỉa/Pruned)"
                    else:
                        dom_str = "['Up', 'Down', 'Left', 'Right']"
            lines.append(f"| {var_name:<5} | {status:<17} | {dom_str:<37} |")
        lines.append("+-------+-------------------+---------------------------------------+")
        
        return "\n".join(lines)

    def format_path(self, path):
        if not path:
            return "Không có đường đi nào được ghi nhận."
        lines = []
        for node in path:
            lines.append(f"{node['name']} | g={node['g']} | h={node['h']} | f={node['f']} | {self.describe_action(node)}")
            lines.append(format_state(node["state"]))
            lines.append("")
        return "\n".join(lines)

    def format_log(self, run_index):
        lines = []
        if run_index >= len(self.runs_steps):
            return ""
        run_steps = self.runs_steps[run_index]
        actual_limit = min(self.step_index, len(run_steps) - 1)
        for index in range(actual_limit + 1):
            step = run_steps[index]
            node = step["expanded"]
            lines.append(
                f"Bước {index + 1}: {step.get('algorithm', '-')} | {step.get('run_label', '-')} | đã duyệt={node.get('name', '-')} | "
                f"g={node.get('g', '-')} | h={node.get('h', '-')} | f={node.get('f', '-')} | {step.get('note', '')}"
            )
        return "\n".join(lines)

    def set_text(self, widget, value):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", value)
        widget.see("end")
        widget.config(state="disabled")

    def previous_step(self):
        self.stop_auto()
        self.show_step(self.step_index - 1)

    def next_step(self):
        self.stop_auto()
        self.show_step(self.step_index + 1)

    def toggle_auto(self):
        if self.auto_running:
            self.stop_auto()
            return
        if not self.steps:
            self.run_algorithm()
        self.auto_running = True
        self.auto_button.config(text="Tạm dừng")
        self.run_auto()

    def run_auto(self):
        if not self.auto_running:
            return
        if self.step_index >= len(self.steps) - 1:
            self.stop_auto()
            return
        self.show_step(self.step_index + 1)
        delay = max(100, 1500 - self.speed_var.get())
        self.root.after(delay, self.run_auto)

    def stop_auto(self):
        self.auto_running = False
        self.auto_button.config(text="Chạy tự động")

    def reset_info(self):
        for val_frame in (
            self.algorithm_label, self.run_label, self.start_label, self.goal_label,
            self.step_label, self.node_label, self.action_label, self.g_label,
            self.h_label, self.f_label, self.extra_label
        ):
            if hasattr(val_frame, 'labels'):
                for lbl in val_frame.labels:
                    lbl.config(text="-")
        self.status_label.config(text="Hãy chọn một thuật toán và bấm Chạy.")

    def reset(self):
        self.update_randomized_boards([DEFAULT_START_STATES[0]], DEFAULT_GOAL_STATES, "Đã reset về trạng thái ban đầu.")
