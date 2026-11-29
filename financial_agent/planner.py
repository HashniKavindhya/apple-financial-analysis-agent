def planner_node(state):

    completed = state.get("steps_done", [])

    if "RETRIEVE" not in completed:
        decision = "RETRIEVE"

    elif "CALCULATE" not in completed:
        decision = "CALCULATE"

    elif "REPORT" not in completed:
        decision = "REPORT"

    else:
        decision = "FINISH"

    print("Planner decision:", decision)

    return {
        "next_action": decision
    }