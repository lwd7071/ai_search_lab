import random
from .common import (
    MOVES,
    MAX_EXPAND,
    make_node,
    move_state,
    build_step,
    heuristic,
    RANDOM_SEED,
)


def get_utility(state, goals):
    # MAX wants to reach goal (minimize h), so utility is -h
    return -heuristic(state, goals)


def build_minimax_steps(start, goals, run_label="Run 1", max_depth=2, game_turns=15):
    """
    Simulates an adversarial game between Agent (MAX) and Opponent (MIN).
    MAX uses bounded Minimax search (depth=2) to pick the move maximizing utility (-h).
    MIN picks the move minimizing utility (pulling away from goal).
    """
    steps = []
    curr_state = start
    node_counter = 0
    curr_node = make_node(f"S{node_counter}", curr_state, goals)
    path = [curr_node]

    def minimax(state, depth, is_max):
        if state in set(goals) or depth == 0:
            return get_utility(state, goals), None

        best_move = None
        if is_max:
            max_eval = -float("inf")
            for action in MOVES:
                nxt = move_state(state, action)
                if nxt is None:
                    continue
                ev, _ = minimax(nxt, depth - 1, False)
                if ev > max_eval:
                    max_eval = ev
                    best_move = action
            return max_eval if best_move else get_utility(state, goals), best_move
        else:
            min_eval = float("inf")
            for action in MOVES:
                nxt = move_state(state, action)
                if nxt is None:
                    continue
                ev, _ = minimax(nxt, depth - 1, True)
                if ev < min_eval:
                    min_eval = ev
                    best_move = action
            return min_eval if best_move else get_utility(state, goals), best_move

    for turn in range(game_turns):
        if curr_state in set(goals):
            steps.append(
                build_step(
                    "[Đối kháng] Minimax",
                    run_label,
                    start,
                    goals,
                    curr_node,
                    path=path,
                    note=f"Lượt {turn}: Đã đạt đến đích! MAX thắng.",
                    is_goal=True,
                    stopped=True,
                )
            )
            break

        is_max_turn = turn % 2 == 0
        player = "MAX (Tác tử)" if is_max_turn else "MIN (Đối thủ)"
        val, best_action = minimax(curr_state, max_depth, is_max_turn)

        if best_action is None:
            steps.append(
                build_step(
                    "[Đối kháng] Minimax",
                    run_label,
                    start,
                    goals,
                    curr_node,
                    path=path,
                    note=f"Lượt {turn} ({player}): Không còn nước đi hợp lệ. Bế tắc!",
                    stopped=True,
                )
            )
            break

        nxt_state = move_state(curr_state, best_action)
        node_counter += 1
        nxt_node = make_node(
            f"S{node_counter}",
            nxt_state,
            goals,
            curr_node["name"],
            best_action,
            curr_node["g"] + 1,
            curr_node["depth"] + 1,
        )
        path.append(nxt_node)

        steps.append(
            build_step(
                "[Đối kháng] Minimax",
                run_label,
                start,
                goals,
                curr_node,
                children=[nxt_node],
                path=path,
                note=f"Lượt {turn} ({player}): Giá trị cây Minimax={val}. Nước đi={best_action}.",
                is_goal=nxt_state in set(goals),
                stopped=nxt_state in set(goals),
                metrics={"Minimax_Val": val, "Player": player, "depth": f"{curr_node['depth']+1}/{max_depth}"},
            )
        )

        curr_state = nxt_state
        curr_node = nxt_node

        if curr_state in set(goals):
            break

    if steps and not steps[-1]["is_goal"] and not steps[-1]["stopped"]:
        steps[-1]["note"] += f" | Trò chơi kết thúc sau {game_turns} lượt."
        steps[-1]["stopped"] = True

    return steps


def build_alphabeta_steps(start, goals, run_label="Run 1", max_depth=4, game_turns=15):
    """
    Simulates an adversarial game using Alpha-Beta Pruning.
    Allows searching deeper (depth=4) due to pruning efficiency.
    """
    steps = []
    curr_state = start
    node_counter = 0
    curr_node = make_node(f"S{node_counter}", curr_state, goals)
    path = [curr_node]

    def alphabeta(state, depth, alpha, beta, is_max):
        if state in set(goals) or depth == 0:
            return get_utility(state, goals), None

        best_move = None
        if is_max:
            max_eval = -float("inf")
            for action in MOVES:
                nxt = move_state(state, action)
                if nxt is None:
                    continue
                ev, _ = alphabeta(nxt, depth - 1, alpha, beta, False)
                if ev > max_eval:
                    max_eval = ev
                    best_move = action
                alpha = max(alpha, ev)
                if beta <= alpha:
                    break  # Beta cutoff
            return max_eval if best_move else get_utility(state, goals), best_move
        else:
            min_eval = float("inf")
            for action in MOVES:
                nxt = move_state(state, action)
                if nxt is None:
                    continue
                ev, _ = alphabeta(nxt, depth - 1, alpha, beta, True)
                if ev < min_eval:
                    min_eval = ev
                    best_move = action
                beta = min(beta, ev)
                if beta <= alpha:
                    break  # Alpha cutoff
            return min_eval if best_move else get_utility(state, goals), best_move

    for turn in range(game_turns):
        if curr_state in set(goals):
            steps.append(
                build_step(
                    "[Đối kháng] Alpha-Beta Pruning",
                    run_label,
                    start,
                    goals,
                    curr_node,
                    path=path,
                    note=f"Lượt {turn}: Đã đạt đến đích! MAX thắng.",
                    is_goal=True,
                    stopped=True,
                )
            )
            break

        is_max_turn = turn % 2 == 0
        player = "MAX (Tác tử)" if is_max_turn else "MIN (Đối thủ)"
        val, best_action = alphabeta(curr_state, max_depth, -float("inf"), float("inf"), is_max_turn)

        if best_action is None:
            steps.append(
                build_step(
                    "[Đối kháng] Alpha-Beta Pruning",
                    run_label,
                    start,
                    goals,
                    curr_node,
                    path=path,
                    note=f"Lượt {turn} ({player}): Không còn nước đi hợp lệ. Bế tắc!",
                    stopped=True,
                )
            )
            break

        nxt_state = move_state(curr_state, best_action)
        node_counter += 1
        nxt_node = make_node(
            f"S{node_counter}",
            nxt_state,
            goals,
            curr_node["name"],
            best_action,
            curr_node["g"] + 1,
            curr_node["depth"] + 1,
        )
        path.append(nxt_node)

        steps.append(
            build_step(
                "[Đối kháng] Alpha-Beta Pruning",
                run_label,
                start,
                goals,
                curr_node,
                children=[nxt_node],
                path=path,
                note=f"Lượt {turn} ({player}): Giá trị Alpha-Beta={val}. Nước đi={best_action}.",
                is_goal=nxt_state in set(goals),
                stopped=nxt_state in set(goals),
                metrics={"AlphaBeta_Val": val, "Player": player, "depth": f"{curr_node['depth']+1}/{max_depth}"},
            )
        )

        curr_state = nxt_state
        curr_node = nxt_node

        if curr_state in set(goals):
            break

    if steps and not steps[-1]["is_goal"] and not steps[-1]["stopped"]:
        steps[-1]["note"] += f" | Trò chơi kết thúc sau {game_turns} lượt."
        steps[-1]["stopped"] = True

    return steps


def build_expectimax_steps(start, goals, run_label="Run 1", max_depth=2, game_turns=15):
    """
    Simulates Expectimax search.
    MAX (Agent) chooses move maximizing expected utility.
    CHANCE (Environment) picks a move uniformly at random.
    """
    steps = []
    curr_state = start
    node_counter = 0
    curr_node = make_node(f"S{node_counter}", curr_state, goals)
    path = [curr_node]
    rng = random.Random(RANDOM_SEED)

    def expectimax(state, depth, is_max):
        if state in set(goals) or depth == 0:
            return get_utility(state, goals), None

        if is_max:
            max_eval = -float("inf")
            best_move = None
            for action in MOVES:
                nxt = move_state(state, action)
                if nxt is None:
                    continue
                ev, _ = expectimax(nxt, depth - 1, False)
                if ev > max_eval:
                    max_eval = ev
                    best_move = action
            return max_eval if best_move else get_utility(state, goals), best_move
        else:
            # Chance node: average over all valid child utilities
            valid_moves = []
            total_eval = 0
            for action in MOVES:
                nxt = move_state(state, action)
                if nxt is None:
                    continue
                valid_moves.append(action)
                ev, _ = expectimax(nxt, depth - 1, True)
                total_eval += ev
            if not valid_moves:
                return get_utility(state, goals), None
            avg_eval = total_eval / len(valid_moves)
            return avg_eval, rng.choice(valid_moves)

    for turn in range(game_turns):
        if curr_state in set(goals):
            steps.append(
                build_step(
                    "[Đối kháng] Expectimax",
                    run_label,
                    start,
                    goals,
                    curr_node,
                    path=path,
                    note=f"Lượt {turn}: Đã đạt đến đích! MAX thắng.",
                    is_goal=True,
                    stopped=True,
                )
            )
            break

        is_max_turn = turn % 2 == 0
        player = "MAX (Tác tử)" if is_max_turn else "CHANCE (Môi trường)"
        val, best_action = expectimax(curr_state, max_depth, is_max_turn)

        if best_action is None:
            steps.append(
                build_step(
                    "[Đối kháng] Expectimax",
                    run_label,
                    start,
                    goals,
                    curr_node,
                    path=path,
                    note=f"Lượt {turn} ({player}): Không còn nước đi hợp lệ. Bế tắc!",
                    stopped=True,
                )
            )
            break

        nxt_state = move_state(curr_state, best_action)
        node_counter += 1
        nxt_node = make_node(
            f"S{node_counter}",
            nxt_state,
            goals,
            curr_node["name"],
            best_action,
            curr_node["g"] + 1,
            curr_node["depth"] + 1,
        )
        path.append(nxt_node)

        steps.append(
            build_step(
                "[Đối kháng] Expectimax",
                run_label,
                start,
                goals,
                curr_node,
                children=[nxt_node],
                path=path,
                note=f"Lượt {turn} ({player}): Giá trị kỳ vọng={val:.2f}. Nước đi={best_action}.",
                is_goal=nxt_state in set(goals),
                stopped=nxt_state in set(goals),
                metrics={"Expected_Val": val, "Player": player, "depth": f"{curr_node['depth']+1}/{max_depth}"},
            )
        )

        curr_state = nxt_state
        curr_node = nxt_node

        if curr_state in set(goals):
            break

    if steps and not steps[-1]["is_goal"] and not steps[-1]["stopped"]:
        steps[-1]["note"] += f" | Mô phỏng kết thúc sau {game_turns} lượt."
        steps[-1]["stopped"] = True

    return steps
