import random
from .common import (
    MOVES,
    CSP_K,
    CSP_MAX_EXPAND,
    RANDOM_SEED,
    make_node,
    move_state,
    build_step,
    get_name,
    heuristic,
)


def get_opposite_action(action):
    ops = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}
    return ops.get(action)


def build_csp_backtracking_steps(start, goals, run_label="Run 1"):
    steps = []
    node_counter = [0]
    
    def backtrack(assignment, current_state, current_node, path):
        if len(steps) >= CSP_MAX_EXPAND: return None
        is_goal = current_state in set(goals)
        steps.append(build_step("[CSP] Quay lui (Backtracking)", run_label, start, goals, current_node, path=path, note=f"A: {assignment}" if not is_goal else "Đã gán thành công cả 9 ô không vi phạm ràng buộc.", is_goal=is_goal, stopped=is_goal, metrics={"assigned": len(assignment), "rem": CSP_K - len(assignment)}))
        if is_goal: return assignment
        if len(assignment) == CSP_K: return None
        
        last_action = assignment[-1] if assignment else None
        for action in ["Up", "Down", "Left", "Right"]:
            if last_action and action == get_opposite_action(last_action): continue
            next_state = move_state(current_state, action)
            if next_state is None: continue
            
            node_counter[0] += 1
            child_node = make_node(get_name(node_counter[0]), next_state, goals, current_node["name"], action, current_node["g"]+1, current_node["depth"]+1)
            res = backtrack(assignment + [action], next_state, child_node, path + [child_node])
            if res is not None: return res
        
        if assignment:
            steps.append(build_step("[CSP] Quay lui (Backtracking)", run_label, start, goals, current_node, path=path, note=f"Backtrack từ {assignment}", stopped=True, metrics={"assigned": len(assignment), "rem": CSP_K - len(assignment), "backtrack": True}))
        return None

    start_node = make_node(get_name(0), start, goals)
    backtrack([], start, start_node, [start_node])
    return steps


def build_csp_forward_checking_steps(start, goals, run_label="Run 1"):
    steps = []
    node_counter = [0]
    
    def backtrack_fc(assignment, current_state, current_node, path):
        if len(steps) >= CSP_MAX_EXPAND: return None
        is_goal = current_state in set(goals)
        h_val = heuristic(current_state, goals)
        rem_steps = CSP_K - len(assignment)
        is_pruned = h_val > rem_steps
        
        steps.append(build_step("[CSP] Quay lui + FC (Forward Checking)", run_label, start, goals, current_node, path=path, note=f"A: {assignment} | h={h_val}, rem={rem_steps}" + (" (ĐÃ TỈA)" if is_pruned else ""), is_goal=is_goal, stopped=is_pruned, metrics={"assigned": len(assignment), "rem": rem_steps, "h": h_val, "pruned": is_pruned}))
        if is_goal: return assignment
        if is_pruned or len(assignment) == CSP_K: return None
        
        last_action = assignment[-1] if assignment else None
        for action in ["Up", "Down", "Left", "Right"]:
            if last_action and action == get_opposite_action(last_action): continue
            next_state = move_state(current_state, action)
            if next_state is None: continue
            
            node_counter[0] += 1
            child_node = make_node(get_name(node_counter[0]), next_state, goals, current_node["name"], action, current_node["g"]+1, current_node["depth"]+1)
            res = backtrack_fc(assignment + [action], next_state, child_node, path + [child_node])
            if res is not None: return res
        return None

    start_node = make_node(get_name(0), start, goals)
    backtrack_fc([], start, start_node, [start_node])
    return steps


def build_csp_min_conflicts_steps(start, goals, run_label="Run 1"):
    steps = []
    rng = random.Random(RANDOM_SEED)
    assignment = []
    curr = start
    for _ in range(CSP_K):
        actions = ["Up", "Down", "Left", "Right"]
        rng.shuffle(actions)
        chosen = actions[0]
        for a in actions:
            if move_state(curr, a) is not None:
                chosen = a
                curr = move_state(curr, a)
                break
        assignment.append(chosen)
        
    def evaluate(assign):
        st = start
        conflicts = 0
        nodes = []
        for a in assign:
            nxt = move_state(st, a)
            if nxt is None:
                conflicts += 10
                nodes.append((st, a))
            else:
                st = nxt
                nodes.append((st, a))
        conflicts += heuristic(st, goals)
        return conflicts, st, nodes

    for step_iter in range(CSP_MAX_EXPAND):
        conflicts, final_state, path_nodes = evaluate(assignment)
        is_goal = conflicts == 0 and final_state in set(goals)
        
        current_node = make_node("S0", start, goals)
        built_path = [current_node]
        for idx, (st, act) in enumerate(path_nodes):
            current_node = make_node(f"S{idx+1}", st, goals, current_node["name"], act, current_node["g"]+1, current_node["depth"]+1)
            built_path.append(current_node)
            
        steps.append(build_step("[CSP] Tìm kiếm cục bộ (Min-Conflicts)", run_label, start, goals, current_node, path=built_path, note=f"Lặp {step_iter}: xung đột={conflicts}", is_goal=is_goal, metrics={"iter": step_iter, "conflicts": conflicts}))
        if is_goal: break
            
        idx_to_change = rng.randint(0, CSP_K - 1)
        best_act = assignment[idx_to_change]
        best_conf = conflicts
        
        for act in ["Up", "Down", "Left", "Right"]:
            if act == assignment[idx_to_change]: continue
            test_assign = list(assignment)
            test_assign[idx_to_change] = act
            c, _, _ = evaluate(test_assign)
            if c < best_conf:
                best_conf = c
                best_act = act
        assignment[idx_to_change] = best_act
        
    return steps


def build_csp_ac3_steps(start, goals, run_label="Run 1"):
    steps = []
    node_counter = [0]
    
    def backtrack_ac3(assignment, current_state, current_node, domains, path):
        if len(steps) >= CSP_MAX_EXPAND: return None
        is_goal = current_state in set(goals)
        d_str = "/".join(["".join(d[0] for d in dom) for dom in domains])
        steps.append(build_step("[CSP] Quay lui + MAC (AC-3)", run_label, start, goals, current_node, path=path, note=f"Gán: {assignment} | D={d_str}" if not is_goal else "Đã gán thành công cả 9 ô. Nhất quán cung (Arc consistent).", is_goal=is_goal, stopped=is_goal, metrics={"assigned": len(assignment), "rem": CSP_K - len(assignment), "arc_consistent": True}))
        if is_goal: return assignment
        if len(assignment) == CSP_K: return None
        
        idx = len(assignment)
        valid_actions = domains[idx]
        
        for action in valid_actions:
            next_state = move_state(current_state, action)
            if next_state is None: continue
                
            next_domains = [list(d) for d in domains]
            if idx + 1 < CSP_K:
                opposite = get_opposite_action(action)
                if opposite in next_domains[idx+1]:
                    next_domains[idx+1].remove(opposite)
                if not next_domains[idx+1]: continue
                    
            node_counter[0] += 1
            child_node = make_node(get_name(node_counter[0]), next_state, goals, current_node["name"], action, current_node["g"]+1, current_node["depth"]+1)
            res = backtrack_ac3(assignment + [action], next_state, child_node, next_domains, path + [child_node])
            if res is not None: return res
        return None

    start_node = make_node(get_name(0), start, goals)
    initial_domains = [["Up", "Down", "Left", "Right"] for _ in range(CSP_K)]
    backtrack_ac3([], start, start_node, initial_domains, [start_node])
    return steps
