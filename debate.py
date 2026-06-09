from agents import (
    get_agent_perspective,
    get_round_summary,
    get_final_summary,
    extract_project_features,
    AGENTS
)

debate_state = {
    "project_type": "",
    "project_description": "",
    "project_features": {},
    "rounds": {},
    "current_round": 0,
    "completed": False
}

def initialize_debate(project_type: str, project_description: str, project_features: dict = {}):
    global debate_state
    debate_state = {
        "project_type": project_type,
        "project_description": project_description,
        "project_features": project_features,
        "rounds": {},
        "current_round": 0,
        "completed": False
    }

def run_round(round_number: int) -> dict:
    global debate_state

    project_type = debate_state["project_type"]
    project_description = debate_state["project_description"]
    project_features = debate_state["project_features"]

    perspectives = {}
    conversation_history = []

    # Build history from previous rounds
    for prev_round_num, prev_round_data in debate_state["rounds"].items():
        for agent_key, agent_data in prev_round_data["perspectives"].items():
            conversation_history.append({
                "role": "user",
                "content": f"Round {prev_round_num} - {agent_data['name']}: {agent_data['response']}"
            })
        conversation_history.append({
            "role": "assistant",
            "content": f"Round {prev_round_num} Moderator: {prev_round_data['summary']}"
        })

    # Each agent speaks one by one, seeing previous agents' responses
    for agent_key in AGENTS.keys():
        perspective = get_agent_perspective(
            agent_key=agent_key,
            project_type=project_type,
            project_description=project_description,
            project_features=project_features,
            round_number=round_number,
            previous_perspectives=perspectives,
            conversation_history=conversation_history
        )
        perspectives[agent_key] = perspective

    summary = get_round_summary(
        project_type=project_type,
        project_description=project_description,
        round_number=round_number,
        perspectives=perspectives
    )

    round_data = {
        "round_number": round_number,
        "perspectives": perspectives,
        "summary": summary
    }

    debate_state["rounds"][round_number] = round_data
    debate_state["current_round"] = round_number
    return round_data

def run_final_summary() -> str:
    global debate_state
    final_summary = get_final_summary(
        project_type=debate_state["project_type"],
        project_description=debate_state["project_description"],
        all_rounds=debate_state["rounds"]
    )
    debate_state["completed"] = True
    debate_state["final_summary"] = final_summary
    return final_summary

def get_debate_state() -> dict:
    return debate_state

def reset_debate():
    global debate_state
    debate_state = {
        "project_type": "",
        "project_description": "",
        "project_features": {},
        "rounds": {},
        "current_round": 0,
        "completed": False
    }