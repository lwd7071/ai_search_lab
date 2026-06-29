import heapq
import itertools
import math
import random
from collections import deque

DEFAULT_START_STATES = [
    (
        (2, 8, 3),
        (1, 6, 4),
        (7, 0, 5),
    ),
    (
        (1, 2, 3),
        (4, 0, 6),
        (7, 5, 8),
    ),
]

DEFAULT_GOAL_STATES = [
    (
        (1, 2, 3),
        (8, 0, 4),
        (7, 6, 5),
    ),
    (
        (1, 2, 3),
        (4, 5, 6),
        (7, 8, 0),
    ),
]

MOVES = {
    "Up": (-1, 0),
    "Down": (1, 0),
    "Left": (0, -1),
    "Right": (0, 1),
}

# 26 algorithms categorized nicely
ALGORITHMS = [
    # 1. Uninformed Search
    "[Không thông tin] BFS",
    "[Không thông tin] DFS",
    "[Không thông tin] Tìm kiếm sâu hạn chế (DLS)",
    "[Không thông tin] Sâu dần (IDS)",
    "[Không thông tin] Chi phí đồng nhất (UCS)",
    "[Không thông tin] Tìm kiếm hai chiều",
    # 2. Informed Search
    "[Có thông tin] Tìm kiếm tham lam (Greedy)",
    "[Có thông tin] Tìm kiếm A*",
    "[Có thông tin] Tìm kiếm A* có trọng số",
    "[Có thông tin] Tìm kiếm IDA*",
    # 3. Local Search
    "[Cục bộ] Leo đồi đơn giản",
    "[Cục bộ] Leo đồi dốc nhất",
    "[Cục bộ] Leo đồi ngẫu nhiên (Stochastic)",
    "[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)",
    "[Cục bộ] Tìm kiếm chùm cục bộ (Local Beam)",
    "[Cục bộ] Leo đồi khởi động lại ngẫu nhiên",
    # 4. Complex Environments
    "[Môi trường phức tạp] Tìm kiếm AND-OR",
    "[Môi trường phức tạp] Tìm kiếm không quan sát",
    "[Môi trường phức tạp] Tìm kiếm quan sát một phần",
    "[Môi trường phức tạp] Tìm kiếm trực tuyến (Online)",
    # 5. CSP Search
    "[CSP] Quay lui (Backtracking)",
    "[CSP] Kiểm tra phía trước (Forward Checking)",
    "[CSP] Tối thiểu mâu thuẫn (Min Conflicts)",
    "[CSP] AC-3",
    # 6. Adversarial Search
    "[Đối kháng] Minimax",
    "[Đối kháng] Cắt tỉa Alpha-Beta",
    "[Đối kháng] Expectimax",
]

RANDOM_SEED = 42
MAX_EXPAND = 5000
MAX_DEPTH = 35
MAX_LOCAL_STEPS = 200
MAX_PARTIAL_CANDIDATES = 60
BEAM_K = 3
MAX_RESTART = 12
MAX_STEPS_PER_RESTART = 70
RANDOM_SCRAMBLE_STEPS = 12
SA_T0 = 10.0
SA_TMIN = 0.01
SA_ALPHA = 0.95
ANDOR_MAX_DEPTH = 20
NO_OBS_MAX_EXPAND = 3000
PARTIAL_OBS_MAX_EXPAND = 3000
NONDET_BRANCH = 2

# CSP Settings
CSP_K = 15
CSP_MAX_EXPAND = 2000


def flatten(state):
    return [value for row in state for value in row]


def to_state(values):
    return tuple(tuple(values[index * 3 : index * 3 + 3]) for index in range(3))


def format_state(state):
    return "\n".join(" ".join("_" if value == 0 else str(value) for value in row) for row in state)


def compact_state(state):
    return "/".join("".join(str(value) for value in row) for row in state)


def find_zero(state):
    for row in range(3):
        for col in range(3):
            if state[row][col] == 0:
                return row, col
    return -1, -1


def move_state(state, action):
    row, col = find_zero(state)
    d_row, d_col = MOVES[action]
    next_row = row + d_row
    next_col = col + d_col

    if not (0 <= next_row < 3 and 0 <= next_col < 3):
        return None

    new_state = [list(item) for item in state]
    new_state[row][col], new_state[next_row][next_col] = new_state[next_row][next_col], new_state[row][col]
    return tuple(tuple(item) for item in new_state)


def inversion_parity(state):
    values = [value for value in flatten(state) if value != 0]
    inversions = 0
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            if values[i] > values[j]:
                inversions += 1
    return inversions % 2


def is_valid_state(state):
    values = flatten(state)
    return sorted(values) == list(range(9))


def is_solvable_with_any_goal(state, goals):
    state_parity = inversion_parity(state)
    return any(state_parity == inversion_parity(goal) for goal in goals)


def parse_state_tokens(text, allow_unknown=False):
    cleaned = text.replace(",", " ").replace(";", " ")
    raw_tokens = cleaned.split()
    if len(raw_tokens) == 1 and len(raw_tokens[0].replace("/", "")) == 9:
        tokens = list(raw_tokens[0].replace("/", ""))
    elif len(raw_tokens) == 3 and all(len(token) == 3 for token in raw_tokens):
        tokens = list("".join(raw_tokens))
    else:
        tokens = cleaned.replace("/", " ").split()
    if len(tokens) != 9:
        raise ValueError("Mỗi trạng thái cần đúng 9 ô.")

    values = []
    for token in tokens:
        if allow_unknown and token == "?":
            values.append("?")
        elif token.isdigit() and 0 <= int(token) <= 8:
            values.append(int(token))
        else:
            raise ValueError(f"Ô không hợp lệ: {token}")
    return values


def parse_state(text):
    values = parse_state_tokens(text)
    state = to_state(values)
    if not is_valid_state(state):
        raise ValueError("Trạng thái phải chứa đúng các số 0..8, không trùng lặp.")
    return state


def parse_state_list(text):
    states = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        states.append(parse_state(line))
    return states


def expand_partial_start(text, goals, max_candidates=MAX_PARTIAL_CANDIDATES):
    values = parse_state_tokens(text, allow_unknown=True)
    known = [value for value in values if value != "?"]
    if len(set(known)) != len(known):
        raise ValueError("Partial start bị trùng số đã biết.")

    missing = [value for value in range(9) if value not in known]
    unknown_positions = [index for index, value in enumerate(values) if value == "?"]
    if len(missing) != len(unknown_positions):
        raise ValueError("Partial start không khớp số ô chưa biết.")

    candidates = []
    for permutation in itertools.permutations(missing):
        filled = list(values)
        for position, value in zip(unknown_positions, permutation):
            filled[position] = value
        state = to_state(filled)
        if is_valid_state(state) and is_solvable_with_any_goal(state, goals):
            candidates.append(state)

    unique_candidates = list(dict.fromkeys(candidates))
    if len(unique_candidates) > max_candidates:
        rng = random.Random(RANDOM_SEED)
        unique_candidates = rng.sample(unique_candidates, max_candidates)
    return unique_candidates


def goal_positions(goal_state):
    positions = {}
    for row in range(3):
        for col in range(3):
            positions[goal_state[row][col]] = (row, col)
    return positions


def manhattan_to_goal(state, goal_state):
    positions = goal_positions(goal_state)
    total = 0
    for row in range(3):
        for col in range(3):
            value = state[row][col]
            if value == 0:
                continue
            goal_row, goal_col = positions[value]
            total += abs(row - goal_row) + abs(col - goal_col)
    return total


def heuristic(state, goals):
    return min(manhattan_to_goal(state, goal) for goal in goals)


def nearest_goal(state, goals):
    return min(goals, key=lambda goal: manhattan_to_goal(state, goal))


def get_name(index):
    name = ""
    while True:
        name = chr(ord("A") + index % 26) + name
        index = index // 26 - 1
        if index < 0:
            break
    return name


def make_node(name, state, goals, parent=None, action="BẮT ĐẦU", g=0, depth=0, restart=0, beam_round=0, extra_h=None):
    h_value = heuristic(state, goals) if extra_h is None else extra_h
    return {
        "name": name,
        "state": state,
        "parent": parent,
        "action": action,
        "g": g,
        "h": h_value,
        "f": g + h_value,
        "depth": depth,
        "restart": restart,
        "beam_round": beam_round,
    }


def make_neighbor(source, action, state, goals, status="đã kiểm tra"):
    return {
        "source": source["name"],
        "action": action,
        "state": state,
        "h": heuristic(state, goals),
        "status": status,
    }


def valid_neighbors(node, goals, blocked_states=None):
    blocked_states = blocked_states or set()
    neighbors = []
    for action in MOVES:
        new_state = move_state(node["state"], action)
        if new_state is None:
            continue
        status = "đã tránh vòng lặp" if new_state in blocked_states else "đã kiểm tra"
        neighbors.append(make_neighbor(node, action, new_state, goals, status))
    return neighbors


def build_step(
    algorithm,
    run_label,
    start_state,
    goals,
    expanded,
    children=None,
    neighbors=None,
    frontier=None,
    frontier_backward=None,
    explored=None,
    path=None,
    beam=None,
    runs=None,
    note="",
    is_goal=False,
    is_intersection=False,
    stopped=False,
    metrics=None,
):
    return {
        "algorithm": algorithm,
        "run_label": run_label,
        "start_state": start_state,
        "nearest_goal": nearest_goal(expanded["state"], goals) if isinstance(expanded["state"], tuple) and len(expanded["state"]) > 0 and isinstance(expanded["state"][0], tuple) else goals[0],
        "expanded": expanded,
        "children": list(children or []),
        "neighbors": list(neighbors or children or []),
        "frontier": list(frontier or []),
        "frontier_backward": list(frontier_backward or []),
        "explored": list(explored or []),
        "path": list(path or []),
        "beam": list(beam or []),
        "runs": list(runs or []),
        "note": note,
        "is_goal": is_goal,
        "is_intersection": is_intersection,
        "stopped": stopped,
        "metrics": dict(metrics or {}),
    }


def reconstruct_path(node, parents):
    path = []
    current = node
    while current is not None:
        path.append(current)
        parent_name = current["parent"]
        current = parents.get(parent_name)
    path.reverse()
    return path


def random_solvable_state(rng, goals):
    values = list(range(9))
    while True:
        rng.shuffle(values)
        state = to_state(values)
        if state not in goals and is_solvable_with_any_goal(state, goals):
            return state


def random_state(rng):
    values = list(range(9))
    rng.shuffle(values)
    return to_state(values)


def random_goal_state(rng):
    return random_state(rng)


def random_start_for_goals(rng, goals, scramble_steps=RANDOM_SCRAMBLE_STEPS):
    goal = rng.choice(list(goals))
    state = goal
    previous_state = None

    for _ in range(scramble_steps):
        candidates = []
        for action in MOVES:
            next_state = move_state(state, action)
            if next_state is None or next_state == previous_state:
                continue
            candidates.append(next_state)
        if not candidates:
            candidates = [move_state(state, action) for action in MOVES if move_state(state, action) is not None]
        previous_state, state = state, rng.choice(candidates)

    if state == goal:
        return random_start_for_goals(rng, goals, scramble_steps + 1)
    return state


def choose_best_run(run_results, goals):
    successful = [result for result in run_results if any(step["is_goal"] for step in result["steps"])]
    if successful:
        return min(successful, key=lambda result: next(index for index, step in enumerate(result["steps"]) if step["is_goal"]))
    return min(run_results, key=lambda result: (heuristic(result["final_state"], goals) if result["final_state"] else 999, len(result["steps"])))


def display_node_for_step(step):
    if step.get("is_goal") and step.get("children"):
        return step["children"][0]
    if step.get("is_goal") and step.get("path"):
        return step["path"][-1]
    return step["expanded"]


def final_state_from_steps(steps):
    if not steps:
        return DEFAULT_START_STATES[0]
    return display_node_for_step(steps[-1])["state"]


def build_run_summaries(run_results, goals):
    summaries = []
    for result in run_results:
        goal_index = next((index for index, step in enumerate(result["steps"], start=1) if step["is_goal"]), None)
        start_val = result['start']
        if isinstance(start_val, tuple) and len(start_val) > 0 and isinstance(start_val[0], tuple) and len(start_val[0]) == 3 and isinstance(start_val[0][0], int):
            start_str = compact_state(start_val)
        else:
            start_str = f"Belief({len(start_val)} trạng thái)"
        final_h = heuristic(result["final_state"], goals) if result["final_state"] else "-"
        summaries.append(
            f"{result['label']} | bắt đầu={start_str} | "
            f"số bước={len(result['steps'])} | bước đích={goal_index or '-'} | h_cuối={final_h}"
        )
    return summaries
