from collections import deque
from .common import (
    MOVES,
    MAX_EXPAND,
    ANDOR_MAX_DEPTH,
    NO_OBS_MAX_EXPAND,
    PARTIAL_OBS_MAX_EXPAND,
    NONDET_BRANCH,
    RANDOM_SEED,
    make_node,
    move_state,
    find_zero,
    build_step,
    get_name,
    compact_state,
    heuristic,
)


def nondeterministic_results(state, action, rng_seed=RANDOM_SEED):
    primary = move_state(state, action)
    if primary is None:
        return []
    outcomes = [primary]
    row, col = find_zero(state)
    d_row, d_col = MOVES[action]
    orthogonal = [("Up", "Down"), ("Left", "Right")] if d_row != 0 else [("Left", "Right"), ("Up", "Down")]
    for slip_action in orthogonal[0]:
        slip_state = move_state(state, slip_action)
        if slip_state is not None and slip_state != primary:
            outcomes.append(slip_state)
            break
    return outcomes[:NONDET_BRANCH]


def build_andor_steps(start, goals, run_label="Run 1", max_depth=ANDOR_MAX_DEPTH, max_expand=MAX_EXPAND):
    goal_set = set(goals)
    steps = []
    node_counter = 0
    solution = {}

    def or_search(state, path_set, depth):
        nonlocal node_counter, steps
        if len(steps) >= max_expand:
            return False
        if state in goal_set:
            node = make_node(get_name(node_counter), state, goals, depth=depth)
            node_counter += 1
            steps.append(build_step(
                "[Môi trường phức tạp] Tìm kiếm AND-OR", run_label, start, goals, node, path=[node],
                note=f"Nút OR: đạt đến đích tại độ sâu {depth}.", is_goal=True,
            ))
            return True
        if depth >= max_depth:
            return False
        if state in path_set:
            return False

        node = make_node(get_name(node_counter), state, goals, depth=depth)
        node_counter += 1

        for action in MOVES:
            outcomes = nondeterministic_results(state, action)
            if not outcomes:
                continue

            children_info = []
            all_solved = True
            new_path_set = path_set | {state}

            for outcome in outcomes:
                if outcome in solution:
                    child = make_node(get_name(node_counter), outcome, goals, node["name"], action, depth=depth + 1)
                    node_counter += 1
                    children_info.append(child)
                    continue
                if not or_search(outcome, new_path_set, depth + 1):
                    all_solved = False
                    break
                child = make_node(get_name(node_counter), outcome, goals, node["name"], action, depth=depth + 1)
                node_counter += 1
                children_info.append(child)

            if all_solved and children_info:
                solution[state] = (action, [c["state"] for c in children_info])
                outcome_labels = ", ".join(compact_state(c["state"]) for c in children_info)
                steps.append(build_step(
                    "[Môi trường phức tạp] Tìm kiếm AND-OR", run_label, start, goals, node,
                    children=children_info,
                    note=f"Nút AND: hành động={action}, kết quả=[{outcome_labels}]. Đã giải tất cả các nhánh.",
                    is_goal=False,
                ))
                return True

        steps.append(build_step(
            "[Môi trường phức tạp] Tìm kiếm AND-OR", run_label, start, goals, node,
            note=f"Nút OR: không hành động nào dẫn đến đích từ độ sâu {depth}.",
            stopped=True,
        ))
        return False

    solved = or_search(start, set(), 0)
    if steps:
        steps[-1]["stopped"] = True
        if solved:
            steps[-1]["note"] = "Tìm kiếm AND-OR: đã tìm thấy kế hoạch dự phòng."
            steps[-1]["is_goal"] = True
        else:
            steps[-1]["note"] = f"Tìm kiếm AND-OR: không tìm thấy kế hoạch dự phòng trong độ sâu {max_depth}."
    return steps


def belief_apply_action(belief, action):
    new_belief = set()
    for state in belief:
        result = move_state(state, action)
        new_belief.add(result if result is not None else state)
    return frozenset(new_belief)


def belief_heuristic(belief, goals):
    if not belief:
        return 0
    return max(heuristic(state, goals) for state in belief)


def belief_is_goal(belief, goals):
    goal_set = set(goals)
    return all(state in goal_set for state in belief)


def build_no_observation_steps(initial_belief_states, goals, run_label="Run 1", max_expand=NO_OBS_MAX_EXPAND):
    initial_belief = frozenset(initial_belief_states)
    start = min(initial_belief, key=lambda s: heuristic(s, goals))

    steps = []
    node_counter = 0
    queue = deque()
    explored_beliefs = set()
    parents = {}

    start_node = make_node(get_name(node_counter), start, goals)
    start_node["belief_size"] = len(initial_belief)
    queue.append((initial_belief, start_node, [start_node]))
    explored_beliefs.add(initial_belief)

    while queue and len(steps) < max_expand:
        belief, current_node, path = queue.popleft()
        parents[current_node["name"]] = current_node
        is_goal = belief_is_goal(belief, goals)
        b_h = belief_heuristic(belief, goals)

        children = []
        if not is_goal:
            for action in MOVES:
                new_belief = belief_apply_action(belief, action)
                if new_belief in explored_beliefs:
                    continue
                explored_beliefs.add(new_belief)
                node_counter += 1
                rep_state = min(new_belief, key=lambda s: heuristic(s, goals))
                child = make_node(
                    get_name(node_counter), rep_state, goals,
                    current_node["name"], action,
                    current_node["g"] + 1, current_node["depth"] + 1,
                )
                child["belief_size"] = len(new_belief)
                children.append(child)
                queue.append((new_belief, child, path + [child]))

        belief_states_str = ", ".join(compact_state(s) for s in sorted(belief, key=compact_state)[:5])
        if len(belief) > 5:
            belief_states_str += f" ... (+{len(belief) - 5} more)"

        steps.append(build_step(
            "[Môi trường phức tạp] Tìm kiếm không quan sát", run_label, start, goals, current_node,
            children=children,
            frontier=[item[1] for item in list(queue)[:50]],
            explored=list(explored_beliefs)[:50],
            path=path,
            note=f"Cỡ belief={len(belief)}, h_max={b_h}. Trạng thái: [{belief_states_str}]"
                 if not is_goal else f"Đích: tất cả {len(belief)} trạng thái belief đều là đích!",
            is_goal=is_goal,
            stopped=is_goal,
            metrics={"belief_size": len(belief), "h_max": b_h},
        ))
        if is_goal:
            break

    if steps and not steps[-1]["is_goal"]:
        steps[-1]["stopped"] = True
        steps[-1]["note"] += f" | Dừng sau khi duyệt {len(explored_beliefs)} trạng thái belief."
    return steps


def observe_adjacent_tiles(state):
    row, col = find_zero(state)
    observed = [(row, col, 0)]
    for action, (dr, dc) in MOVES.items():
        nr, nc = row + dr, col + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            observed.append((nr, nc, state[nr][nc]))
    return tuple(sorted(observed))


def belief_filter_observation(belief, observation):
    filtered = set()
    for state in belief:
        if observe_adjacent_tiles(state) == observation:
            filtered.add(state)
    return frozenset(filtered) if filtered else belief


def build_partial_observation_steps(initial_belief_states, goals, run_label="Run 1", max_expand=PARTIAL_OBS_MAX_EXPAND):
    true_state = list(initial_belief_states)[0]
    initial_obs = observe_adjacent_tiles(true_state)
    initial_belief = belief_filter_observation(frozenset(initial_belief_states), initial_obs)
    start = true_state

    steps = []
    node_counter = 0
    queue = deque()
    explored_beliefs = set()
    parents = {}

    start_node = make_node(get_name(node_counter), start, goals)
    start_node["belief_size"] = len(initial_belief)
    queue.append((initial_belief, start_node, [start_node]))
    explored_beliefs.add(initial_belief)

    while queue and len(steps) < max_expand:
        belief, current_node, path = queue.popleft()
        parents[current_node["name"]] = current_node
        is_goal = belief_is_goal(belief, goals)
        b_h = belief_heuristic(belief, goals)

        children = []
        if not is_goal:
            for action in MOVES:
                new_belief_raw = belief_apply_action(belief, action)
                obs_groups = {}
                for state in new_belief_raw:
                    obs = observe_adjacent_tiles(state)
                    obs_groups.setdefault(obs, set()).add(state)
                largest_group_obs = max(obs_groups, key=lambda o: len(obs_groups[o]))
                new_belief = frozenset(obs_groups[largest_group_obs])

                if new_belief in explored_beliefs:
                    continue
                explored_beliefs.add(new_belief)
                node_counter += 1
                rep_state = min(new_belief, key=lambda s: heuristic(s, goals))
                child = make_node(
                    get_name(node_counter), rep_state, goals,
                    current_node["name"], action,
                    current_node["g"] + 1, current_node["depth"] + 1,
                )
                child["belief_size"] = len(new_belief)
                children.append(child)
                queue.append((new_belief, child, path + [child]))

        belief_states_str = ", ".join(compact_state(s) for s in sorted(belief, key=compact_state)[:5])
        if len(belief) > 5:
            belief_states_str += f" ... (+{len(belief) - 5} more)"
        obs_str = str(observe_adjacent_tiles(current_node["state"]))

        steps.append(build_step(
            "[Môi trường phức tạp] Tìm kiếm quan sát một phần", run_label, start, goals, current_node,
            children=children,
            frontier=[item[1] for item in list(queue)[:50]],
            explored=list(explored_beliefs)[:50],
            path=path,
            note=(f"Cỡ belief={len(belief)} (sau khi tỉa theo quan sát), h_max={b_h}. Quan sát={obs_str}")
                 if not is_goal else f"Đích: tất cả {len(belief)} trạng thái belief đều là đích!",
            is_goal=is_goal,
            stopped=is_goal,
            metrics={"belief_size": len(belief), "h_max": b_h},
        ))
        if is_goal:
            break

    if steps and not steps[-1]["is_goal"]:
        steps[-1]["stopped"] = True
        steps[-1]["note"] += f" | Dừng sau khi duyệt {len(explored_beliefs)} trạng thái belief."
    return steps


def build_online_search_steps(start, goals, run_label="Run 1"):
    steps = []
    H = {}
    def h(s):
        return H.get(s, heuristic(s, goals))
        
    current_state = start
    node_counter = [0]
    current_node = make_node("S0", current_state, goals)
    path = [current_node]
    
    for _ in range(MAX_EXPAND):
        is_goal = current_state in set(goals)
        steps.append(build_step(
            "[Môi trường phức tạp] Tìm kiếm trực tuyến (Online)", run_label, start, goals, current_node,
            path=path,
            note=f"H hiện tại={h(current_state)}",
            is_goal=is_goal,
            stopped=is_goal,
            metrics={"learned_h": h(current_state)}
        ))
        
        if is_goal:
            break
            
        min_f = float('inf')
        best_a = None
        best_next_state = None
        
        for action in ["Up", "Down", "Left", "Right"]:
            next_state = move_state(current_state, action)
            if next_state is not None:
                f_val = 1 + h(next_state)
                if f_val < min_f:
                    min_f = f_val
                    best_a = action
                    best_next_state = next_state
                    
        H[current_state] = max(h(current_state), min_f)
        
        if best_a is None:
            steps.append(build_step("[Môi trường phức tạp] Tìm kiếm trực tuyến (Online)", run_label, start, goals, current_node, path=path, note="Bế tắc!", stopped=True))
            break
            
        node_counter[0] += 1
        current_state = best_next_state
        current_node = make_node(get_name(node_counter[0]), current_state, goals, current_node["name"], best_a, current_node["g"]+1, current_node["depth"]+1)
        path.append(current_node)
        
    return steps
