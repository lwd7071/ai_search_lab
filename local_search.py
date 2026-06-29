import math
import random
from .common import (
    MOVES,
    MAX_LOCAL_STEPS,
    BEAM_K,
    MAX_RESTART,
    MAX_STEPS_PER_RESTART,
    RANDOM_SEED,
    SA_T0,
    SA_TMIN,
    SA_ALPHA,
    make_node,
    valid_neighbors,
    build_step,
    get_name,
    compact_state,
    random_solvable_state,
)


def build_simple_hill_steps(start, goals, run_label="Run 1", max_steps=MAX_LOCAL_STEPS):
    steps = []
    current = make_node("A", start, goals)
    path = [current]
    path_states = {start}
    node_counter = 0

    for _ in range(max_steps):
        if current["state"] in set(goals):
            steps.append(build_step("[Cục bộ] Leo đồi đơn giản", run_label, start, goals, current, path=path, note="Đã tìm thấy đích.", is_goal=True, stopped=True))
            return steps
        neighbors = valid_neighbors(current, goals, path_states)
        chosen_neighbor = None
        for neighbor in neighbors:
            if neighbor["status"] == "loop avoided":
                continue
            if neighbor["h"] < current["h"]:
                neighbor["status"] = "chosen"
                chosen_neighbor = neighbor
                break
            neighbor["status"] = "not better"

        if chosen_neighbor is None:
            steps.append(build_step("[Cục bộ] Leo đồi đơn giản", run_label, start, goals, current, neighbors=neighbors, path=path, note="Dừng ở điểm cực đại/tối ưu cục bộ.", stopped=True))
            return steps

        node_counter += 1
        child = make_node(get_name(node_counter), chosen_neighbor["state"], goals, current["name"], chosen_neighbor["action"], current["g"] + 1, current["depth"] + 1)
        next_path = path + [child]
        steps.append(build_step("[Cục bộ] Leo đồi đơn giản", run_label, start, goals, current, neighbors=neighbors, children=[child], path=next_path, note=f"Chọn láng giềng tốt hơn đầu tiên {child['name']} ({current['h']} -> {child['h']}).", is_goal=child["state"] in set(goals), stopped=child["state"] in set(goals)))
        current = child
        path.append(current)
        path_states.add(current["state"])
        if current["state"] in set(goals):
            return steps
    steps.append(build_step("[Cục bộ] Leo đồi đơn giản", run_label, start, goals, current, path=path, note=f"Dừng sau {max_steps} bước.", stopped=True))
    return steps


def build_steepest_hill_steps(start, goals, run_label="Run 1", max_steps=MAX_LOCAL_STEPS):
    steps = []
    current = make_node("A", start, goals)
    path = [current]
    path_states = {start}
    node_counter = 0

    for _ in range(max_steps):
        if current["state"] in set(goals):
            steps.append(build_step("[Cục bộ] Leo đồi dốc nhất", run_label, start, goals, current, path=path, note="Đã tìm thấy đích.", is_goal=True, stopped=True))
            return steps
        neighbors = valid_neighbors(current, goals, path_states)
        candidates = [neighbor for neighbor in neighbors if neighbor["status"] != "loop avoided" and neighbor["h"] < current["h"]]
        for neighbor in neighbors:
            neighbor["status"] = "candidate" if neighbor in candidates else neighbor["status"] if neighbor["status"] == "loop avoided" else "not better"
        if not candidates:
            steps.append(build_step("[Cục bộ] Leo đồi dốc nhất", run_label, start, goals, current, neighbors=neighbors, path=path, note="Dừng ở điểm cực đại/tối ưu cục bộ.", stopped=True))
            return steps
        best_neighbor = min(candidates, key=lambda item: item["h"])
        best_neighbor["status"] = "chosen"
        node_counter += 1
        child = make_node(get_name(node_counter), best_neighbor["state"], goals, current["name"], best_neighbor["action"], current["g"] + 1, current["depth"] + 1)
        next_path = path + [child]
        steps.append(build_step("[Cục bộ] Leo đồi dốc nhất", run_label, start, goals, current, neighbors=neighbors, children=[child], path=next_path, note=f"Chọn láng giềng tốt nhất {child['name']} ({current['h']} -> {child['h']}).", is_goal=child["state"] in set(goals), stopped=child["state"] in set(goals)))
        current = child
        path.append(current)
        path_states.add(current["state"])
        if current["state"] in set(goals):
            return steps
    steps.append(build_step("[Cục bộ] Leo đồi dốc nhất", run_label, start, goals, current, path=path, note=f"Dừng sau {max_steps} bước.", stopped=True))
    return steps


def build_stochastic_hill_steps(start, goals, run_label="Run 1", max_steps=MAX_LOCAL_STEPS):
    rng = random.Random(RANDOM_SEED)
    steps = []
    current = make_node("A", start, goals)
    path = [current]
    path_states = {start}
    node_counter = 0

    for _ in range(max_steps):
        if current["state"] in set(goals):
            steps.append(build_step("[Cục bộ] Leo đồi ngẫu nhiên (Stochastic)", run_label, start, goals, current, path=path, note="Đã tìm thấy đích.", is_goal=True, stopped=True))
            return steps
        neighbors = valid_neighbors(current, goals, path_states)
        candidates = [neighbor for neighbor in neighbors if neighbor["status"] != "loop avoided" and neighbor["h"] < current["h"]]
        for neighbor in neighbors:
            neighbor["status"] = "better candidate" if neighbor in candidates else neighbor["status"] if neighbor["status"] == "loop avoided" else "not better"
        if not candidates:
            steps.append(build_step("[Cục bộ] Leo đồi ngẫu nhiên (Stochastic)", run_label, start, goals, current, neighbors=neighbors, path=path, note="Dừng ở điểm cực đại/tối ưu cục bộ.", stopped=True))
            return steps
        chosen_neighbor = rng.choice(candidates)
        chosen_neighbor["status"] = "chosen"
        node_counter += 1
        child = make_node(get_name(node_counter), chosen_neighbor["state"], goals, current["name"], chosen_neighbor["action"], current["g"] + 1, current["depth"] + 1)
        next_path = path + [child]
        steps.append(build_step("[Cục bộ] Leo đồi ngẫu nhiên (Stochastic)", run_label, start, goals, current, neighbors=neighbors, children=[child], path=next_path, note=f"Chọn ngẫu nhiên láng giềng tốt hơn {child['name']} ({current['h']} -> {child['h']}).", is_goal=child["state"] in set(goals), stopped=child["state"] in set(goals)))
        current = child
        path.append(current)
        path_states.add(current["state"])
        if current["state"] in set(goals):
            return steps
    steps.append(build_step("[Cục bộ] Leo đồi ngẫu nhiên (Stochastic)", run_label, start, goals, current, path=path, note=f"Dừng sau {max_steps} bước.", stopped=True))
    return steps


def build_simulated_annealing_steps(start, goals, run_label="Run 1", max_steps=MAX_LOCAL_STEPS, t0=SA_T0, t_min=SA_TMIN, alpha=SA_ALPHA):
    rng = random.Random(RANDOM_SEED)
    steps = []
    current = make_node("A", start, goals)
    path = [current]
    temperature = t0
    node_counter = 0
    goal_set = set(goals)

    for _ in range(max_steps):
        if current["state"] in goal_set:
            steps.append(build_step("[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)", run_label, start, goals, current, path=path, note="Đã tìm thấy đích.", is_goal=True, stopped=True, metrics={"T": temperature}))
            return steps
        if temperature <= t_min:
            steps.append(build_step("[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)", run_label, start, goals, current, path=path, note=f"Dừng vì T={temperature:.4f} <= Tmin={t_min}.", stopped=True, metrics={"T": temperature}))
            return steps

        neighbors = valid_neighbors(current, goals)
        chosen_neighbor = rng.choice(neighbors)
        delta = chosen_neighbor["h"] - current["h"]
        probability = 1.0 if delta < 0 else math.exp(-delta / temperature)
        roll = rng.random()
        accepted = delta < 0 or roll < probability
        chosen_neighbor["status"] = "chosen accepted" if accepted else "chosen rejected"
        for neighbor in neighbors:
            if "chosen" not in neighbor["status"]:
                neighbor["status"] = "not chosen"

        child = None
        if accepted:
            node_counter += 1
            child = make_node(get_name(node_counter), chosen_neighbor["state"], goals, current["name"], chosen_neighbor["action"], current["g"] + 1, current["depth"] + 1)
        next_temperature = alpha * temperature
        metrics = {"T": temperature, "delta": delta, "p": probability, "random": roll, "accepted": accepted}
        note = (
            f"T={temperature:.4f}, delta={delta}, p={probability:.4f}, random={roll:.4f}. "
            f"{'Chấp nhận' if accepted else 'Từ chối'} láng giềng."
        )
        steps.append(
            build_step(
                "[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)",
                run_label,
                start,
                goals,
                current,
                children=[child] if child else [],
                neighbors=neighbors,
                path=path + [child] if child else path,
                note=note,
                is_goal=bool(child and child["state"] in goal_set),
                stopped=bool(child and child["state"] in goal_set),
                metrics=metrics,
            )
        )
        if accepted:
            current = child
            path.append(current)
        temperature = next_temperature
        if current["state"] in goal_set:
            return steps
    steps.append(build_step("[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)", run_label, start, goals, current, path=path, note=f"Dừng sau {max_steps} bước.", stopped=True, metrics={"T": temperature}))
    return steps


def build_local_beam_steps(start, goals, run_label="Run 1", k=BEAM_K, max_steps=MAX_LOCAL_STEPS):
    steps = []
    goal_set = set(goals)
    node_counter = 0
    start_node = make_node("A", start, goals, beam_round=0)
    beam = [start_node]
    seen_states = {start}

    for round_index in range(max_steps):
        goal_node = next((node for node in beam if node["state"] in goal_set), None)
        if goal_node is not None:
            steps.append(build_step("[Cục bộ] Tìm kiếm chùm cục bộ (Local Beam)", run_label, start, goals, goal_node, beam=beam, frontier=beam, path=[goal_node], note=f"Đã tìm thấy đích trong chùm tại {goal_node['name']}.", is_goal=True, stopped=True))
            return steps

        all_neighbors = []
        for node in beam:
            for neighbor in valid_neighbors(node, goals):
                if neighbor["state"] in seen_states:
                    neighbor["status"] = "duplicate"
                all_neighbors.append(neighbor)

        fresh_neighbors = [neighbor for neighbor in all_neighbors if neighbor["status"] != "duplicate"]
        if not fresh_neighbors:
            steps.append(build_step("[Cục bộ] Tìm kiếm chùm cục bộ (Local Beam)", run_label, start, goals, beam[0], neighbors=all_neighbors, beam=beam, frontier=beam, note="Dừng vì tất cả láng giềng đều trùng lặp.", stopped=True))
            return steps

        selected = sorted(fresh_neighbors, key=lambda item: item["h"])[:k]
        next_beam = []
        for neighbor in all_neighbors:
            neighbor["status"] = "chosen" if neighbor in selected else neighbor["status"] if neighbor["status"] == "duplicate" else "rejected"
        for neighbor in selected:
            node_counter += 1
            child = make_node(get_name(node_counter), neighbor["state"], goals, neighbor["source"], neighbor["action"], round_index + 1, round_index + 1, beam_round=round_index + 1)
            next_beam.append(child)
            seen_states.add(child["state"])

        steps.append(build_step("[Cục bộ] Tìm kiếm chùm cục bộ (Local Beam)", run_label, start, goals, beam[0], children=next_beam, neighbors=all_neighbors, frontier=next_beam, beam=beam, note=f"Giữ {len(next_beam)}/{k} ứng viên chùm tốt nhất.", is_goal=any(node["state"] in goal_set for node in next_beam), stopped=any(node["state"] in goal_set for node in next_beam)))
        beam = next_beam
        if any(node["state"] in goal_set for node in beam):
            return steps
    steps.append(build_step("[Cục bộ] Tìm kiếm chùm cục bộ (Local Beam)", run_label, start, goals, beam[0], beam=beam, frontier=beam, note=f"Dừng sau {max_steps} vòng chùm.", stopped=True))
    return steps


def build_random_restart_steps(start, goals, run_label="Run 1", max_restart=MAX_RESTART, max_steps_per_restart=MAX_STEPS_PER_RESTART):
    rng = random.Random(RANDOM_SEED)
    all_steps = []
    restart_log = []
    best_last = None
    node_counter = 0
    cumulative_explored = set()

    for restart_index in range(1, max_restart + 1):
        current_state = start if restart_index == 1 else random_solvable_state(rng, goals)
        current = make_node(get_name(node_counter), current_state, goals, restart=restart_index)
        node_counter += 1
        path = [current]
        path_states = {current_state}
        cumulative_explored.add(current_state)
        restart_log.append(f"Khởi động lại #{restart_index}: bắt đầu {current['name']} h={current['h']} state={compact_state(current_state)}")

        for _ in range(max_steps_per_restart):
            best_last = current
            cumulative_explored.add(current["state"])
            if current["state"] in set(goals):
                restart_log.append(f"Khởi động lại #{restart_index}: tìm thấy đích tại {current['name']}")
                all_steps.append(build_step("[Cục bộ] Leo đồi khởi động lại ngẫu nhiên", run_label, start, goals, current, path=path, explored=list(cumulative_explored), runs=restart_log, note=f"Đã tìm thấy đích ở lần khởi động lại #{restart_index}.", is_goal=True, stopped=True))
                return all_steps
            neighbors = valid_neighbors(current, goals, path_states)
            candidates = [neighbor for neighbor in neighbors if neighbor["status"] != "loop avoided" and neighbor["h"] < current["h"]]
            for neighbor in neighbors:
                neighbor["status"] = "candidate" if neighbor in candidates else neighbor["status"] if neighbor["status"] == "loop avoided" else "not better"
            if not candidates:
                restart_log.append(f"Khởi động lại #{restart_index}: tối ưu cục bộ tại {current['name']} h={current['h']}")
                all_steps.append(build_step("[Cục bộ] Leo đồi khởi động lại ngẫu nhiên", run_label, start, goals, current, neighbors=neighbors, path=path, explored=list(cumulative_explored), runs=restart_log, note=f"Khởi động lại #{restart_index} bị kẹt; chuyển sang lần tiếp theo.", stopped=True))
                break
            best_neighbor = min(candidates, key=lambda item: item["h"])
            best_neighbor["status"] = "chosen"
            child = make_node(get_name(node_counter), best_neighbor["state"], goals, current["name"], best_neighbor["action"], current["g"] + 1, current["depth"] + 1, restart=restart_index)
            node_counter += 1
            cumulative_explored.add(child["state"])
            all_steps.append(build_step("[Cục bộ] Leo đồi khởi động lại ngẫu nhiên", run_label, start, goals, current, children=[child], neighbors=neighbors, path=path, explored=list(cumulative_explored), runs=restart_log, note=f"Khởi động lại #{restart_index}: chọn láng giềng tốt nhất {child['name']} ({current['h']} -> {child['h']})."))
            current = child
            path.append(current)
            path_states.add(current["state"])

    if all_steps:
        all_steps[-1]["note"] = f"Không tìm thấy đích sau {max_restart} lần khởi động lại. h tốt nhất={best_last['h'] if best_last else '-'}. Đã dừng."
        all_steps[-1]["stopped"] = True
    return all_steps
