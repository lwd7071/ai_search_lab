import heapq
from .common import (
    MOVES,
    MAX_EXPAND,
    make_node,
    move_state,
    build_step,
    reconstruct_path,
    get_name,
    heuristic,
)


def build_priority_steps(start, goals, algorithm, run_label="Run 1", max_expand=MAX_EXPAND, weight=1.0):
    goal_set = set(goals)
    node_counter = 0
    tie_counter = 0
    start_node = make_node(get_name(node_counter), start, goals)
    
    if algorithm == "[Có thông tin] Tìm kiếm tham lam (Greedy)":
        priority_key = lambda node: node["h"]
        note_text = "Hàng đợi ưu tiên theo h(n)."
    elif algorithm == "[Có thông tin] Tìm kiếm A* có trọng số":
        priority_key = lambda node: node["g"] + weight * node["h"]
        note_text = f"Hàng đợi ưu tiên theo f(n) = g(n) + {weight}*h(n)."
    else:
        priority_key = lambda node: node["f"]
        note_text = "Hàng đợi ưu tiên theo f(n) = g(n) + h(n)."

    heap = [(priority_key(start_node), tie_counter, start_node)]
    best_cost = {start: priority_key(start_node)}
    parents = {}
    reached = {}
    steps = []

    while heap and len(steps) < max_expand:
        _, _, current = heapq.heappop(heap)
        current_best = best_cost.get(current["state"])
        if current_best is not None and priority_key(current) > current_best:
            continue
        if current["state"] in reached and current["g"] >= reached[current["state"]]["g"]:
            continue

        reached[current["state"]] = current
        parents[current["name"]] = current
        is_goal = current["state"] in goal_set
        children = []

        if not is_goal:
            for action in MOVES:
                new_state = move_state(current["state"], action)
                if new_state is None:
                    continue
                g_new = current["g"] + 1
                if new_state in reached and g_new >= reached[new_state]["g"]:
                    continue
                node_counter += 1
                child = make_node(
                    get_name(node_counter),
                    new_state,
                    goals,
                    current["name"],
                    action,
                    g_new,
                    current["depth"] + 1,
                )
                child_priority = priority_key(child)
                if new_state in best_cost and child_priority >= best_cost[new_state]:
                    continue
                children.append(child)
                best_cost[new_state] = child_priority
                tie_counter += 1
                heapq.heappush(heap, (child_priority, tie_counter, child))

        frontier_nodes = [item[2] for item in sorted(heap, key=lambda item: (item[0], item[1]))]
        steps.append(
            build_step(
                algorithm,
                run_label,
                start,
                goals,
                current,
                children=children,
                frontier=frontier_nodes,
                explored=list(reached.values()),
                path=reconstruct_path(current, parents),
                note="Đã tìm thấy đích." if is_goal else note_text,
                is_goal=is_goal,
            )
        )
        if is_goal:
            break
    return steps


def build_greedy_steps(start, goals, run_label="Run 1", max_expand=MAX_EXPAND):
    return build_priority_steps(start, goals, "[Có thông tin] Tìm kiếm tham lam (Greedy)", run_label, max_expand)


def build_astar_steps(start, goals, run_label="Run 1", max_expand=MAX_EXPAND):
    return build_priority_steps(start, goals, "[Có thông tin] Tìm kiếm A*", run_label, max_expand)


def build_weighted_astar_steps(start, goals, run_label="Run 1", max_expand=MAX_EXPAND, weight=2.0):
    return build_priority_steps(start, goals, "[Có thông tin] Tìm kiếm A* có trọng số", run_label, max_expand, weight=weight)


def build_idastar_steps(start, goals, run_label="Run 1", max_expand=MAX_EXPAND):
    """
    IDA* Search (Iterative Deepening A*).
    Expands nodes using depth-first search but cuts off when f(n) > threshold.
    Threshold increases to the minimum f-value that exceeded the previous threshold.
    """
    goal_set = set(goals)
    start_node = make_node("A", start, goals)
    threshold = start_node["f"]
    all_steps = []
    node_counter = [0]

    while len(all_steps) < max_expand:
        min_exceeded = [float("inf")]
        stack = [(start_node, [start_node])]
        explored = {}
        iteration_steps = []
        goal_found = False

        while stack and len(all_steps) + len(iteration_steps) < max_expand:
            current, path = stack.pop()
            f_val = current["f"]

            if f_val > threshold:
                if f_val < min_exceeded[0]:
                    min_exceeded[0] = f_val
                iteration_steps.append(
                    build_step(
                        "[Có thông tin] Tìm kiếm IDA*",
                        run_label,
                        start,
                        goals,
                        current,
                        path=path,
                        note=f"f({f_val}) > threshold({threshold}). Cắt tỉa.",
                        stopped=True,
                        metrics={"threshold": threshold},
                    )
                )
                continue

            if current["state"] in explored and current["g"] >= explored[current["state"]]:
                continue
            explored[current["state"]] = current["g"]

            is_goal = current["state"] in goal_set
            children = []

            if not is_goal:
                for action in reversed(list(MOVES)):
                    new_state = move_state(current["state"], action)
                    if new_state is None or new_state in [node["state"] for node in path]:
                        continue
                    node_counter[0] += 1
                    child = make_node(
                        get_name(node_counter[0]),
                        new_state,
                        goals,
                        current["name"],
                        action,
                        current["g"] + 1,
                        current["depth"] + 1,
                    )
                    children.append(child)
                    stack.append((child, path + [child]))
                children.reverse()

            iteration_steps.append(
                build_step(
                    "[Có thông tin] Tìm kiếm IDA*",
                    run_label,
                    start,
                    goals,
                    current,
                    children=children,
                    path=path,
                    note=f"Duyệt trong ngưỡng threshold={threshold}. f={f_val}." if not is_goal else f"Đã tìm thấy đích tại threshold={threshold}.",
                    is_goal=is_goal,
                    metrics={"threshold": threshold},
                )
            )

            if is_goal:
                goal_found = True
                break

        all_steps.extend(iteration_steps)
        if goal_found:
            break
        if min_exceeded[0] == float("inf"):
            if all_steps:
                all_steps[-1]["note"] = "Tìm kiếm IDA*: Không tìm thấy giải pháp."
                all_steps[-1]["stopped"] = True
            break
        old_threshold = threshold
        threshold = min_exceeded[0]
        all_steps.append(
            build_step(
                "[Có thông tin] Tìm kiếm IDA*",
                run_label,
                start,
                goals,
                start_node,
                path=[start_node],
                note=f"Vòng lặp kết thúc. Threshold hiện tại = {old_threshold} → tăng lên {threshold}.",
                metrics={"threshold": threshold},
            )
        )

    return all_steps[:max_expand]
