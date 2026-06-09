import streamlit as st
import json
from agents import get_agent_perspective, get_round_summary, get_final_summary, extract_project_features, AGENTS

st.set_page_config(page_title="DesignDebate", page_icon="🏛️", layout="wide")

st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
    .agent-box {
        background: #ffffff;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        border-left: 4px solid #ddd;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }
    .agent-name {
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 8px;
    }
    .round-header {
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 700;
        margin: 24px 0 12px;
    }
    .citation-box {
        margin-top: 8px;
        font-size: 0.72rem;
        color: #666;
        background: #f5f5f5;
        padding: 5px 10px;
        border-radius: 6px;
        border-left: 3px solid #ccc;
    }
    .stButton button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────
defaults = {
    'initialized': False,
    'features': {},
    'rounds': {},
    'current_round': 0,
    'project_type': '',
    'project_desc': '',
    'recommendations': [],
    'final_summary': '',
    'spoken_rounds': []
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

ROUND_NAMES  = {1: "① Initialization", 2: "② Critique & Conflict", 3: "③ Negotiation & Update"}
ROUND_COLORS = {1: "#4A90D9", 2: "#E74C3C", 3: "#5CB85C"}

VOICE_PROFILES = {
    "architect":      {"rate": 1.1,  "pitch": 1.15, "gender": "female"},
    "civil_engineer": {"rate": 1.0,  "pitch": 0.85, "gender": "male"},
    "sustainability": {"rate": 1.05, "pitch": 1.2,  "gender": "female"},
}

# ── Render static agent (already spoken) ─────────────────────
def render_agent_static(agent):
    response = agent.get('response', '').strip()
    if not response:
        return
    cited = agent.get('cited_standard', '').strip()
    citation_html = f"<div class='citation-box'>📎 {cited}</div>" if cited else ""
    st.markdown(f"""
<div class='agent-box' style='border-left-color:{agent["color"]}'>
    <div class='agent-name' style='color:{agent["color"]}'>{agent["emoji"]} {agent["name"]}</div>
    <div style='font-size:0.88rem;line-height:1.75;color:#1a1a1a;'>{response}</div>
    {citation_html}
</div>""", unsafe_allow_html=True)
    reasoning = agent.get('reasoning', '').strip()
    if reasoning:
        with st.expander(f"🧠 {agent['name']} — XAI Reasoning"):
            st.markdown(reasoning)

# ── Render new round with typewriter + voice ──────────────────
def render_round_with_typewriter(perspectives, round_num):
    agents_data = []
    for agent_key, agent in perspectives.items():
        response = agent.get('response', '').strip()
        if not response:
            continue
        profile = VOICE_PROFILES.get(agent_key, {"rate": 1.0, "pitch": 1.0, "gender": "male"})
        safe_text = (response
            .replace("\\", " ")
            .replace("'", " ")
            .replace('"', ' ')
            .replace("\n", " ")
            .replace("\r", " "))
        word_count = len(safe_text.split())
        speech_ms = int((word_count / (profile['rate'] * 2.5)) * 1000)
        char_delay = max(12, min(35, speech_ms // max(len(safe_text), 1)))
        cited = agent.get('cited_standard', '').strip()
        agents_data.append({
            "key": agent_key,
            "name": agent.get('name', ''),
            "emoji": agent.get('emoji', ''),
            "color": agent.get('color', '#888'),
            "text": safe_text,
            "rate": profile['rate'],
            "pitch": profile['pitch'],
            "gender": profile['gender'],
            "charDelay": char_delay,
            "citation": cited
        })

    if not agents_data:
        return

    # Build HTML containers
    containers_html = f"""
<div style='margin-bottom:14px;'>
    <button id='mute_btn_{round_num}' onclick='toggleMute_{round_num}()'
        style='padding:5px 18px; border:1px solid #ddd; border-radius:20px;
               background:#fff; cursor:pointer; font-size:0.78rem;
               font-weight:600; color:#555;'>
        🔇 Mute
    </button>
</div>"""

    for a in agents_data:
        uid = f"{a['key']}_{round_num}"
        citation_html = f"<div class='citation-box'>📎 {a['citation']}</div>" if a['citation'] else ""
        containers_html += f"""
<div class='agent-box' style='border-left-color:{a["color"]}; min-height:60px;'>
    <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;'>
        <div class='agent-name' style='color:{a["color"]}; margin-bottom:0;'>{a["emoji"]} {a["name"]}</div>
        <span id='status_{uid}'
            style='font-size:0.7rem; color:#aaa;'></span>
    </div>
    <div style='font-size:0.88rem; line-height:1.75; color:#1a1a1a;' id='text_{uid}'></div>
    {citation_html}
</div>"""

    agents_json = json.dumps(agents_data)

    html = f"""
{containers_html}

<script>
(function() {{
    var RN = {round_num};
    var agents = {agents_json};
    var isMuted = false;
    var currentIndex = 0;
    var activeUtterance = null;

    function pickVoice(gender) {{
        var voices = window.speechSynthesis.getVoices();
        var en = voices.filter(function(v) {{ return v.lang.startsWith('en'); }});
        var picked = null;
        if (gender === 'female') {{
            picked = en.find(function(v) {{
                return v.name.includes('Zira') || v.name.includes('Samantha') ||
                       v.name.includes('Karen') || v.name.includes('Victoria') ||
                       v.name.toLowerCase().includes('female');
            }});
            if (!picked) picked = en[0];
        }} else {{
            picked = en.find(function(v) {{
                return v.name.includes('David') || v.name.includes('Daniel') ||
                       v.name.includes('Mark') || v.name.toLowerCase().includes('male');
            }});
            if (!picked) picked = en[1] || en[0];
        }}
        return picked;
    }}

    function runAgent(index) {{
        if (index >= agents.length) return;
        currentIndex = index;
        var agent = agents[index];
        var uid = agent.key + '_' + RN;
        var el = document.getElementById('text_' + uid);
        var status = document.getElementById('status_' + uid);
        if (!el) {{ runAgent(index + 1); return; }}

        if (status) status.textContent = '🎙 speaking...';

        var i = 0;
        var done = false;

        // Typewriter — always runs
        function typeNext() {{
            if (i < agent.text.length) {{
                el.textContent += agent.text.charAt(i);
                i++;
                setTimeout(typeNext, agent.charDelay);
            }} else {{
                if (!done) {{
                    done = true;
                    if (status) status.textContent = '✓';
                    setTimeout(function() {{ runAgent(index + 1); }}, 800);
                }}
            }}
        }}

        // Voice — runs in parallel, does NOT control flow
        function startVoice() {{
            if (isMuted) return;
            if (activeUtterance) window.speechSynthesis.cancel();
            activeUtterance = new SpeechSynthesisUtterance(agent.text);
            activeUtterance.rate = agent.rate;
            activeUtterance.pitch = agent.pitch;
            var voice = pickVoice(agent.gender);
            if (voice) activeUtterance.voice = voice;
            window.speechSynthesis.speak(activeUtterance);
        }}

        var voices = window.speechSynthesis.getVoices();
        if (voices.length === 0) {{
            window.speechSynthesis.onvoiceschanged = function() {{
                startVoice();
            }};
        }} else {{
            startVoice();
        }}

        typeNext();
    }}

    // Mute toggle — never affects flow
    window['toggleMute_' + RN] = function() {{
        var btn = document.getElementById('mute_btn_' + RN);
        isMuted = !isMuted;
        if (isMuted) {{
            window.speechSynthesis.cancel();
            btn.textContent = '🔊 Unmute';
            btn.style.background = '#fff0f0';
            btn.style.borderColor = '#ffcccc';
        }} else {{
            btn.textContent = '🔇 Mute';
            btn.style.background = '#fff';
            btn.style.borderColor = '#ddd';
            // Resume voice for current agent
            if (currentIndex < agents.length) {{
                var agent = agents[currentIndex];
                var uid = agent.key + '_' + RN;
                var el = document.getElementById('text_' + uid);
                var spoken = el ? el.textContent : '';
                var remaining = agent.text.substring(spoken.length);
                if (remaining.length > 0) {{
                    activeUtterance = new SpeechSynthesisUtterance(remaining);
                    activeUtterance.rate = agent.rate;
                    activeUtterance.pitch = agent.pitch;
                    var voice = pickVoice(agent.gender);
                    if (voice) activeUtterance.voice = voice;
                    window.speechSynthesis.speak(activeUtterance);
                }}
            }}
        }}
    }};

    // Start
    runAgent(0);
}})();
</script>
"""
    total_height = 70 + len(agents_data) * 180
    st.components.v1.html(html, height=total_height)

    # Reasoning expanders
    for agent_key, agent in perspectives.items():
        reasoning = agent.get('reasoning', '').strip()
        if reasoning and agent.get('response', '').strip():
            with st.expander(f"🧠 {agent.get('name','')} — XAI Reasoning"):
                st.markdown(reasoning)

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏛️ DesignDebate")
    st.caption("Multi-Agent AI for Architectural Practice")
    st.divider()

    if not st.session_state.initialized:
        project_type = st.selectbox("Project Type", [
            "", "Hotel", "Restaurant", "Housing Complex",
            "Senior Housing", "School", "Office Building",
            "Hospital", "Mixed-Use Development"
        ])
        project_desc = st.text_area(
            "Project Description",
            placeholder="A three-storey school in Aalborg, Denmark, for 400 students...",
            height=150
        )
        if st.button("Initialize Debate →", type="primary"):
            if not project_type:
                st.error("Please select a project type.")
            elif not project_desc.strip():
                st.error("Please describe the project.")
            else:
                with st.spinner("Analyzing project..."):
                    features = extract_project_features(project_type, project_desc)
                    st.session_state.features = features
                    st.session_state.project_type = project_type
                    st.session_state.project_desc = project_desc
                    st.session_state.initialized = True
                    st.session_state.current_round = 1
                st.rerun()
    else:
        features = st.session_state.features
        st.markdown(f"**{st.session_state.project_type}**")
        st.caption(features.get('summary', ''))
        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"📍 **Location**  \n{features.get('location','—')}")
            st.markdown(f"💰 **Budget**  \n{features.get('budget','—')}")
        with col2:
            st.markdown(f"📐 **Size**  \n{features.get('size','—')}")
            st.markdown(f"⏱ **Timeline**  \n{features.get('timeline','—')}")

        st.divider()
        reqs = features.get('key_requirements', [])
        if reqs:
            st.markdown("**🎯 Requirements**")
            st.markdown(" ".join([f"`{r}`" for r in reqs]))

        challenges = features.get('main_challenges', [])
        if challenges:
            st.markdown("**⚠️ Challenges**")
            st.markdown(" ".join([f"`{c}`" for c in challenges]))

        goals = features.get('sustainability_goals', [])
        if goals:
            st.markdown("**🌱 Sustainability**")
            st.markdown(" ".join([f"`{g}`" for g in goals]))

        st.divider()
        for r in [1, 2, 3]:
            if r in st.session_state.rounds:
                st.markdown(f"✅ Round {r} complete")
            elif r == st.session_state.current_round:
                st.markdown(f"▶️ Round {r} — active")
            else:
                st.markdown(f"⬜ Round {r}")

        st.divider()
        if st.button("↺ Reset Session"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

# ── Main Area ─────────────────────────────────────────────────
if not st.session_state.initialized:
    st.markdown("## 🏛️ DesignDebate")
    st.markdown("Set up your project in the sidebar to begin.")

else:
    # Completed rounds
    for round_num in [1, 2, 3]:
        if round_num not in st.session_state.rounds:
            continue

        round_data = st.session_state.rounds[round_num]
        color = ROUND_COLORS[round_num]
        is_new = round_num not in st.session_state.spoken_rounds

        st.markdown(
            f"<div class='round-header' style='color:{color}'>{ROUND_NAMES[round_num]}</div>",
            unsafe_allow_html=True
        )

        if is_new:
            render_round_with_typewriter(round_data['perspectives'], round_num)
            st.session_state.spoken_rounds.append(round_num)
        else:
            for agent_key, agent in round_data['perspectives'].items():
                render_agent_static(agent)

    # Active round
    current = st.session_state.current_round
    if current <= 3 and current not in st.session_state.rounds:
        color = ROUND_COLORS[current]
        st.markdown(
            f"<div class='round-header' style='color:{color}'>{ROUND_NAMES[current]}</div>",
            unsafe_allow_html=True
        )
        btn_label = {
            1: "▶ Start Initialization",
            2: "▶ Start Critique",
            3: "▶ Start Negotiation"
        }[current]

        if st.button(btn_label, type="primary"):
            with st.spinner(f"Round {current} — agents are debating..."):
                perspectives = {}
                conversation_history = []

                for prev_num, prev_data in st.session_state.rounds.items():
                    for ak, ad in prev_data['perspectives'].items():
                        conversation_history.append({
                            "role": "user",
                            "content": f"Round {prev_num} - {ad['name']}: {ad['response']}"
                        })
                    conversation_history.append({
                        "role": "assistant",
                        "content": f"Moderator: {prev_data['summary']}"
                    })

                for agent_key in AGENTS.keys():
                    perspective = get_agent_perspective(
                        agent_key=agent_key,
                        project_type=st.session_state.project_type,
                        project_description=st.session_state.project_desc,
                        project_features=st.session_state.features,
                        round_number=current,
                        previous_perspectives=perspectives,
                        conversation_history=conversation_history
                    )
                    perspectives[agent_key] = perspective

                summary = get_round_summary(
                    project_type=st.session_state.project_type,
                    project_description=st.session_state.project_desc,
                    round_number=current,
                    perspectives=perspectives
                )

                st.session_state.rounds[current] = {
                    'perspectives': perspectives,
                    'summary': summary
                }

                for ak, ad in perspectives.items():
                    if ad.get('recommendation', '').strip():
                        st.session_state.recommendations.append({
                            'agent': ad,
                            'round': current,
                            'text': ad['recommendation'],
                            'citation': ad.get('cited_standard', '')
                        })

                st.session_state.current_round = current + 1
            st.rerun()

    # Final summary
    if len(st.session_state.rounds) == 3:
        if not st.session_state.final_summary:
            if st.button("📋 Generate Final Summary", type="primary"):
                with st.spinner("Generating final project report..."):
                    summary = get_final_summary(
                        project_type=st.session_state.project_type,
                        project_description=st.session_state.project_desc,
                        all_rounds=st.session_state.rounds
                    )
                    st.session_state.final_summary = summary
                st.rerun()
        else:
            st.divider()
            st.markdown("### 📋 Final Project Report")

            if st.session_state.recommendations:
                st.markdown("#### 💡 Key Recommendations")
                for rec in st.session_state.recommendations:
                    a = rec['agent']
                    citation_html = f"<div class='citation-box'>📎 {rec['citation']}</div>" if rec['citation'] else ""
                    st.markdown(f"""
<div class='agent-box' style='border-left-color:{a["color"]}'>
    <div class='agent-name' style='color:{a["color"]}'>{a["emoji"]} {a["name"]} — R{rec["round"]}</div>
    <div style='font-size:0.85rem;color:#1a1a1a;'>{rec["text"]}</div>
    {citation_html}
</div>""", unsafe_allow_html=True)

            st.divider()
            st.markdown("#### 📄 Full Summary")
            st.markdown(st.session_state.final_summary)