import os
from dotenv import load_dotenv

load_dotenv()
client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

AGENTS = {
    "architect": {
        "name": "Architect",
        "emoji": "🏛️",
        "focus": "spatial design, aesthetics, user experience, floor plans, building layout, and functional flow",
        "voice": "You speak with creative confidence, thinking about how people will experience the space.",
        "color": "#4A90D9",
        "voice_profile": {"rate": 1.0, "pitch": 1.15, "gender": "female"}
    },
    "civil_engineer": {
        "name": "Civil Engineer",
        "emoji": "🏗️",
        "focus": "structural integrity, foundation systems, materials selection, MEP systems, and construction feasibility",
        "voice": "You speak with technical precision, grounded in engineering codes and material science.",
        "color": "#E8A838",
        "voice_profile": {"rate": 0.9, "pitch": 0.85, "gender": "male"}
    },
    "sustainability": {
        "name": "Sustainability Specialist",
        "emoji": "🌱",
        "focus": "energy efficiency, carbon footprint, renewable energy, passive design, BREEAM and DGNB certification",
        "voice": "You speak with environmental urgency, connecting design choices to planetary impact.",
        "color": "#5CB85C",
        "voice_profile": {"rate": 1.05, "pitch": 1.25, "gender": "female"}
    }
}

ROUND_INSTRUCTIONS = {
    1: """ROUND 1 - INITIALIZATION. Present your top 2-3 requirements for this project. Be specific and concise. Max 3 sentences.""",
    2: """ROUND 2 - CRITIQUE. Challenge one other agent's position directly. What conflict do you see? Max 3 sentences.""",
    3: """ROUND 3 - NEGOTIATE. Propose one concrete compromise. What will you give up and what is non-negotiable? Max 3 sentences."""
}


def extract_project_features(project_type: str, project_description: str) -> dict:
    """Use Claude to extract key features from project description"""

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=800,
        system="""You are a project analyst. Extract key features from the architectural project description.
You MUST return ONLY a valid JSON object. No explanation. No markdown. No backticks. Just raw JSON.

Example output format:
{"location":"Copenhagen, Denmark","size":"800 sqm, 120 seats","budget":"Moderate","timeline":"18 months","key_requirements":["Warm Scandinavian interior","Floor-to-ceiling windows","Open kitchen concept"],"main_challenges":["Strict noise regulations","Waterfront foundation"],"sustainability_goals":["DGNB certification","Energy efficiency","Natural ventilation"],"special_conditions":["Rooftop terrace","Private events room for 40 people"]}

Extract from the actual description provided. Never return Unknown if the information is clearly in the description.""",
        messages=[{
            "role": "user",
            "content": f"Project Type: {project_type}\nDescription: {project_description}\n\nExtract features as JSON now."
        }]
    )

    import json
    import re

    text = response.content[0].text.strip()

    # Strip any markdown code fences if present
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'^```\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()

    try:
        return json.loads(text)
    except Exception as e:
        print(f"JSON parse error: {e}")
        print(f"Raw response: {text}")
        # Fallback — try to extract JSON object from response
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
        return {
            "location": "Parse error — check terminal",
            "size": "Parse error",
            "budget": "Parse error",
            "timeline": "Parse error",
            "key_requirements": ["Check terminal for error"],
            "main_challenges": [],
            "sustainability_goals": [],
            "special_conditions": []
        }

def get_agent_perspective(
    agent_key: str,
    project_type: str,
    project_description: str,
    project_features: dict,
    round_number: int,
    previous_perspectives: dict = {},
    conversation_history: list = []
) -> dict:

    agent = AGENTS[agent_key]
    round_instruction = ROUND_INSTRUCTIONS[round_number]

    # RAG retrieval
    query = f"{project_type} {agent['focus']}"
    rag_context = retrieve_relevant_context(query, project_type=project_type)

    # Extract RAG sources cited
    rag_sources = []
    if "RELEVANT STANDARDS" in rag_context:
        import re
        sources = re.findall(r'\[([^\]]+)\]', rag_context)
        rag_sources = sources

    # Previous agents context
    previous_context = ""
    if previous_perspectives:
        previous_context = "\n\nOTHER AGENTS' POSITIONS THIS ROUND:\n"
        for key, data in previous_perspectives.items():
            if key != agent_key:
                previous_context += f"\n{AGENTS[key]['emoji']} {AGENTS[key]['name']}:\n{data['response']}\n"

    system_prompt = f"""You are the {agent['name']} in DesignDebate, a multi-agent AI design review system.
Your domain: {agent['focus']}
Your style: {agent['voice']}

{round_instruction}

You MUST use EXACTLY this format with EXACTLY these markers:

REASONING:
- [one short reasoning point - max 10 words]
- [one short reasoning point - max 10 words]

POSITION:
[Your 2-3 sentence statement. You MUST write something here. Never leave this blank.]

RECOMMENDATION:
[One concrete actionable recommendation - 1 sentence]

CITED STANDARD:
[Name one specific standard, guideline, book, or regulation - e.g. "DGNB 2023", "Eurocode 7", "BREEAM International", "EN 16798", "BR18 Danish Building Regulation"]

IMPORTANT: Every section must be filled. Never skip POSITION."""

    messages = conversation_history + [{
        "role": "user",
        "content": f"""Project Type: {project_type}
Project Description: {project_description}
Extracted Features: {project_features}

{rag_context}
{previous_context}

Provide your Round {round_number} perspective."""
    }]

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=250,
        system=system_prompt,
        messages=messages
    )

    full_response = response.content[0].text

    # Parse sections
    reasoning = _extract_section(full_response, "REASONING:", "POSITION:")
    position = _extract_section(full_response, "POSITION:", "RECOMMENDATION:")
    recommendation = _extract_section(full_response, "RECOMMENDATION:", "CITED STANDARD:")
    cited_standard = _extract_section(full_response, "CITED STANDARD:", None)

    return {
        "name": agent["name"],
        "emoji": agent["emoji"],
        "color": agent["color"],
        "reasoning": reasoning,
        "response": position,
        "recommendation": recommendation,
        "cited_standard": cited_standard,
        "rag_sources": rag_sources
    }


def _extract_section(text: str, start_marker: str, end_marker: str) -> str:
    """Extract a section from structured response"""
    try:
        if start_marker not in text:
            return ""
        start = text.index(start_marker) + len(start_marker)
        if end_marker and end_marker in text[start:]:
            end = text.index(end_marker, start)
            return text[start:end].strip()
        return text[start:].strip()
    except:
        return ""


def get_round_summary(
    project_type: str,
    project_description: str,
    round_number: int,
    perspectives: dict
) -> str:

    perspectives_text = "\n\n".join([
        f"{data['emoji']} {data['name']}:\n{data['response']}"
        for key, data in perspectives.items()
    ])

    round_names = {1: "Initialization", 2: "Critique & Conflict", 3: "Negotiation & Update"}

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=300,
        system=f"""You are the Moderator of DesignDebate.
Synthesize Round {round_number} ({round_names[round_number]}) in 3-4 sentences.
- Key agreements and conflicts
- Most critical trade-offs
- One open question that moves design forward
Do not take sides.""",
        messages=[{
            "role": "user",
            "content": f"Project: {project_type}\n\nRound {round_number} perspectives:\n{perspectives_text}\n\nSynthesize."
        }]
    )

    return response.content[0].text


def get_final_summary(
    project_type: str,
    project_description: str,
    all_rounds: dict
) -> str:

    all_rounds_text = ""
    round_names = {1: "Initialization", 2: "Critique & Conflict", 3: "Negotiation & Update"}

    for round_num, round_data in all_rounds.items():
        all_rounds_text += f"\n\n=== ROUND {round_num}: {round_names[round_num]} ===\n"
        for agent_key, data in round_data["perspectives"].items():
            all_rounds_text += f"\n{data['emoji']} {data['name']}:\n{data['response']}\n"
            if data.get('recommendation'):
                all_rounds_text += f"Recommendation: {data['recommendation']}\n"
        all_rounds_text += f"\nModerator: {round_data['summary']}\n"

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1000,
        system="""You are producing the FINAL PROJECT REPORT for DesignDebate.
Structure it exactly like this:

PROJECT OVERVIEW
[2-3 sentences summarizing the project and debate]

KEY AGREEMENTS
- [agreement 1]
- [agreement 2]
- [agreement 3]

KEY CONFLICTS & TRADE-OFFS
- [conflict 1]
- [conflict 2]
- [conflict 3]

RECOMMENDED DESIGN DIRECTIONS
- [recommendation 1]
- [recommendation 2]
- [recommendation 3]
- [recommendation 4]

NEXT STEPS
- [next step 1]
- [next step 2]
- [next step 3]

Be specific, professional, and grounded in what was actually debated.""",
        messages=[{
            "role": "user",
            "content": f"Project: {project_type}\nDescription: {project_description}\n\nFull debate:\n{all_rounds_text}"
        }]
    )

    return response.content[0].text