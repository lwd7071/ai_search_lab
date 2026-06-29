import heapq
from collections import deque
from .common import (
    MOVES,
    MAX_EXPAND,
    MAX_DEPTH,
    make_node,
    move_state,
    build_step,
    reconstruct_path,
    get_name,
)


def build_bfs_steps(start, goals, run_label="Run 1", max_expand=MAX_EXPAND):
    goal_set = set(goals)
    queue = deque()
    explored = set()
    in_frontier = {start}
    parents = {}
    steps = []
    node_counter = 0
    start_node = make_node(get_name(node_counter), start, goals)
    queue.append(start_node)

    while queue and len(steps) < max_expand:
        current = queue.popleft()
        in_frontier.discard(current["state"])
        explored.add(current["state"])
        parents[current["name"]] = current
        is_goal = current["state"] in goal_set
        children = []

        if not is_goal:
            for action in MOVES:
                new_state = move_state(current["state"], action)
                if new_state is None or new_state in explored or new_state in in_frontier:
                    continue
                node_counter += 1
                child = make_node(
                    get_name(node_counter),
                    new_state,
                    goals,
                    current["name"],
                    action,
                    current["g"] + 1,
                    current["depth"] + 1,
                )
                children.append(child)
                queue.append(child)
                in_frontier.add(new_state)

        steps.append(
            build_step(
                "[Không thông tin] BFS",
                run_label,
                start,
                goals,
                current,
                children=children,
                frontier=list(queue),
                explored=list(explored),
                path=reconstruct_path(current, parents),
                note="Đã tìm thấy đích." if is_goal else "Hàng đợi FIFO: duyệt nút cũ nhất trước.",
                is_goal=is_goal,
            )
        )
        if is_goal:
            break
    return steps


def build_dfs_steps(start, goals, run_label="Run 1", max_depth=MAX_DEPTH, max_expand=MAX_EXPAND, algo_name="[Không thông tin] DFS"):
    goal_set = set(goals)
    stack = [make_node("A", start, goals)]
    parents = {}
    explored = set()
    steps = []
    node_counter = 0

    while stack and len(steps) < max_expand:
        current = stack.pop()
        if current["state"] in explored:
            continue
        explored.add(current["state"])
        parents[current["name"]] = current
        is_goal = current["state"] in goal_set
        children = []
        note = "Ngăn xếp LIFO: duyệt nút mới nhất trước."

        if not is_goal:
            if current["depth"] >= max_depth:
                note = f"Đã đạt giới hạn độ sâu {max_depth}."
            else:
                for action in reversed(list(MOVES)):
                    new_state = move_state(current["state"], action)
                    if new_state is None or new_state in explored:
                        continue
                    node_counter += 1
                    child = make_node(
                        get_name(node_counter),
                        new_state,
                        goals,
                        current["name"],
                        action,
                        current["g"] + 1,
                        current["depth"] + 1,
                    )
                    children.append(child)
                    stack.append(child)
                children.reverse()

        steps.append(
            build_step(
                algo_name,
                run_label,
                start,
                goals,
                current,
                children=children,
                frontier=list(reversed(stack)),
                explored=list(explored),
                path=reconstruct_path(current, parents),
                note=note if not is_goal else "Đã tìm thấy đích.",
                is_goal=is_goal,
                metrics={"limit": max_depth},
            )
        )
        if is_goal:
            break
    return steps


def build_dls_steps(start, goals, run_label="Run 1", max_depth=12, max_expand=MAX_EXPAND):
    return build_dfs_steps(start, goals, run_label, max_depth=max_depth, max_expand=max_expand, algo_name="[Không thông tin] Tìm kiếm sâu hạn chế (DLS)")


def build_ids_steps(start, goals, run_label="Run 1", max_depth=MAX_DEPTH, max_expand=MAX_EXPAND):
    all_steps = []
    for limit in range(max_depth + 1):
        steps = build_dfs_steps(start, goals, run_label, max_depth=limit, max_expand=max_expand, algo_name="[Không thông tin] Sâu dần (IDS)")
        for step in steps:
            step["metrics"]["limit"] = limit
            if not step["is_goal"]:
                step["note"] = f"DFS giới hạn độ sâu với limit={limit}."
        all_steps.extend(steps)
        if steps and steps[-1]["is_goal"]:
            break
        if len(all_steps) >= max_expand:
            break
    return all_steps[:max_expand]


def build_ucs_steps(start, goals, run_label="Run 1", max_expand=MAX_EXPAND):
    goal_set = set(goals)
    node_counter = 0
    tie_counter = 0
    start_node = make_node(get_name(node_counter), start, goals)
    heap = [(start_node["g"], tie_counter, start_node)]
    best_cost = {start: start_node["g"]}
    parents = {}
    reached = {}
    steps = []

    while heap and len(steps) < max_expand:
        _, _, current = heapq.heappop(heap)
        current_best = best_cost.get(current["state"])
        if current_best is not None and current["g"] > current_best:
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
                if new_state in best_cost and g_new >= best_cost[new_state]:
                    continue
                children.append(child)
                best_cost[new_state] = g_new
                tie_counter += 1
                heapq.heappush(heap, (g_new, tie_counter, child))

        frontier_nodes = [item[2] for item in sorted(heap, key=lambda item: (item[0], item[1]))]
        steps.append(
            build_step(
                "[Không thông tin] Chi phí đồng nhất (UCS)",
                run_label,
                start,
                goals,
                current,
                children=children,
                frontier=frontier_nodes,
                explored=list(reached.values()),
                path=reconstruct_path(current, parents),
                note="Đã tìm thấy đích." if is_goal else "Hàng đợi ưu tiên theo chi phí g(n).",
                is_goal=is_goal,
            )
        )
        if is_goal:
            break
    return steps


def build_bidirectional_steps(start, goals, run_label="Run 1", max_expand=MAX_EXPAND):
    """
    Bidirectional search: expands forward from start and backward from goals simultaneously.
    """
    if start in set(goals):
        start_node = make_node("F0", start, goals)
        return [build_step("[Không thông tin] Tìm kiếm hai chiều", run_label, start, goals, start_node, path=[start_node], note="Trạng thái bắt đầu đã là đích!", is_goal=True)]

    fwd_queue = deque()
    bwd_queue = deque()

    fwd_explored = {}
    bwd_explored = {}

    fwd_parents = {}
    bwd_parents = {}

    fwd_node_counter = 0
    bwd_node_counter = 0

    fwd_start = make_node(f"F{fwd_node_counter}", start, goals)
    fwd_queue.append(fwd_start)
    fwd_explored[start] = fwd_start
    fwd_parents[fwd_start["name"]] = fwd_start

    for goal in goals:
        bwd_node = make_node(f"B{bwd_node_counter}", goal, goals)
        bwd_node_counter += 1
        bwd_queue.append(bwd_node)
        bwd_explored[goal] = bwd_node
        bwd_parents[bwd_node["name"]] = bwd_node

    steps = []
    opposite_actions = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}

    while fwd_queue and bwd_queue and len(steps) < max_expand:
        # --- Forward Step ---
        if fwd_queue:
            fwd_curr = fwd_queue.popleft()
            fwd_parents[fwd_curr["name"]] = fwd_curr
            fwd_explored[fwd_curr["state"]] = fwd_curr

            # Check intersection
            if fwd_curr["state"] in bwd_explored:
                meet_state = fwd_curr["state"]
                # Reconstruct full path
                fwd_path = reconstruct_path(fwd_curr, fwd_parents)
                bwd_curr = bwd_explored[meet_state]
                bwd_path = reconstruct_path(bwd_curr, bwd_parents)

                # Combine paths: bwd_path goes from Goal to meet_state. We need meet_state to Goal.
                combined_path = list(fwd_path)
                # Reverse bwd_path to get from meet_state child to goal
                rev_bwd = list(reversed(bwd_path))
                for idx in range(1, len(rev_bwd)):
                    prev_node = combined_path[-1]
                    b_node = rev_bwd[idx]
                    # The action from prev_node to b_node is opposite of b_node's stored backward action
                    fwd_action = opposite_actions.get(b_node["action"], "MOVE")
                    new_f_node = make_node(f"P{idx}", b_node["state"], goals, prev_node["name"], fwd_action, prev_node["g"] + 1, prev_node["depth"] + 1)
                    combined_path.append(new_f_node)

                steps.append(
                    build_step(
                        "[Không thông tin] Tìm kiếm hai chiều",
                        run_label,
                        start,
                        goals,
                        fwd_curr,
                        frontier=list(fwd_queue),
                        frontier_backward=list(bwd_queue),
                        explored=list(fwd_explored.values()) + list(bwd_explored.values()),
                        path=combined_path,
                        note=f"Biên tiến & lùi gặp nhau tại {fwd_curr['name']} / {bwd_curr['name']}! Đã tìm thấy đích.",
                        is_goal=True,
                        is_intersection=True,
                    )
                )
                break

            fwd_children = []
            for action in MOVES:
                new_state = move_state(fwd_curr["state"], action)
                if new_state is None or new_state in fwd_explored:
                    continue
                fwd_node_counter += 1
                child = make_node(f"F{fwd_node_counter}", new_state, goals, fwd_curr["name"], action, fwd_curr["g"] + 1, fwd_curr["depth"] + 1)
                fwd_children.append(child)
                fwd_queue.append(child)
                fwd_explored[new_state] = child

            steps.append(
                build_step(
                    "[Không thông tin] Tìm kiếm hai chiều",
                    run_label,
                    start,
                    goals,
                    fwd_curr,
                    children=fwd_children,
                    frontier=list(fwd_queue),
                    frontier_backward=list(bwd_queue),
                    explored=list(fwd_explored.values()) + list(bwd_explored.values()),
                    path=reconstruct_path(fwd_curr, fwd_parents),
                    note=f"Bước tiến: duyệt {fwd_curr['name']} từ Bắt đầu.",
                    is_goal=False,
                )
            )

        # --- Backward Step ---
        if bwd_queue and len(steps) < max_expand:
            bwd_curr = bwd_queue.popleft()
            bwd_parents[bwd_curr["name"]] = bwd_curr
            bwd_explored[bwd_curr["state"]] = bwd_curr

            if bwd_curr["state"] in fwd_explored:
                meet_state = bwd_curr["state"]
                fwd_curr = fwd_explored[meet_state]
                fwd_path = reconstruct_path(fwd_curr, fwd_parents)
                bwd_path = reconstruct_path(bwd_curr, bwd_parents)

                combined_path = list(fwd_path)
                rev_bwd = list(reversed(bwd_path))
                for idx in range(1, len(rev_bwd)):
                    prev_node = combined_path[-1]
                    b_node = rev_bwd[idx]
                    fwd_action = opposite_actions.get(b_node["action"], "MOVE")
                    new_f_node = make_node(f"P{idx}", b_node["state"], goals, prev_node["name"], fwd_action, prev_node["g"] + 1, prev_node["depth"] + 1)
                    combined_path.append(new_f_node)

                steps.append(
                    build_step(
                        "[Không thông tin] Tìm kiếm hai chiều",
                        run_label,
                        start,
                        goals,
                        bwd_curr,
                        frontier=list(fwd_queue),
                        frontier_backward=list(bwd_queue),
                        explored=list(fwd_explored.values()) + list(bwd_explored.values()),
                        path=combined_path,
                        note=f"Biên lùi & tiến gặp nhau tại {fwd_curr['name']} / {bwd_curr['name']}! Đã tìm thấy đích.",
                        is_goal=True,
                        is_intersection=True,
                    )
                )
                break

            bwd_children = []
            for action in MOVES:
                new_state = move_state(bwd_curr["state"], action)
                if new_state is None or new_state in bwd_explored:
                    continue
                bwd_node_counter += 1
                child = make_node(f"B{bwd_node_counter}", new_state, goals, bwd_curr["name"], action, bwd_curr["g"] + 1, bwd_curr["depth"] + 1)
                bwd_children.append(child)
                bwd_queue.append(child)
                bwd_explored[new_state] = child

            steps.append(
                build_step(
                    "[Không thông tin] Tìm kiếm hai chiều",
                    run_label,
                    start,
                    goals,
                    bwd_curr,
                    children=bwd_children,
                    frontier=list(fwd_queue),
                    frontier_backward=list(bwd_queue),
                    explored=list(fwd_explored.values()) + list(bwd_explored.values()),
                    path=reconstruct_path(bwd_curr, bwd_parents),
                    note=f"Bước lùi: duyệt {bwd_curr['name']} từ Đích.",
                    is_goal=False,
                )
            )

    return steps
