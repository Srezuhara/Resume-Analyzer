import streamlit as st
import requests
import plotly.graph_objects as go

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ResumeLens AI",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Mono:wght@300;400;500&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0A0A0F;
    color: #E8E8F0;
}
.stApp { background: #0A0A0F; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 72px;
    font-weight: 900;
    line-height: 1.0;
    letter-spacing: -2px;
    background: linear-gradient(135deg, #FFFFFF 0%, #A0A0C0 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
}
.hero-subtitle {
    font-family: 'DM Mono', monospace;
    font-size: 13px;
    font-weight: 300;
    letter-spacing: 3px;
    color: #5A5A7A;
    text-transform: uppercase;
    margin-bottom: 40px;
}
.accent-line {
    width: 60px; height: 3px;
    background: linear-gradient(90deg, #7C6FFF, #FF6B9D);
    margin: 16px 0 32px 0;
    border-radius: 2px;
}
.card {
    background: #13131A;
    border: 1px solid #1E1E2E;
    border-radius: 16px;
    padding: 28px;
    margin-bottom: 20px;
    position: relative;
    overflow: hidden;
}
.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #7C6FFF, #FF6B9D, #FF9F43);
}
.card-title {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: #5A5A7A;
    margin-bottom: 16px;
}
.score-ring { text-align: center; padding: 20px 0; }
.score-number {
    font-family: 'Playfair Display', serif;
    font-size: 88px;
    font-weight: 900;
    line-height: 1;
    letter-spacing: -3px;
}
.score-label {
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #5A5A7A;
    margin-top: 4px;
}
.tier-badge {
    display: inline-block;
    padding: 6px 16px;
    border-radius: 20px;
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 1px;
    margin-top: 12px;
}
.skill-chip-matched {
    display: inline-block;
    background: rgba(0, 230, 118, 0.1);
    border: 1px solid rgba(0, 230, 118, 0.3);
    color: #00E676;
    padding: 6px 14px;
    border-radius: 20px;
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    margin: 4px;
}
.skill-chip-missing {
    display: inline-block;
    background: rgba(255, 82, 82, 0.1);
    border: 1px solid rgba(255, 82, 82, 0.3);
    color: #FF5252;
    padding: 6px 14px;
    border-radius: 20px;
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    margin: 4px;
}
.section-header {
    font-family: 'Playfair Display', serif;
    font-size: 28px;
    font-weight: 700;
    color: #E8E8F0;
    margin-bottom: 4px;
}
.section-sub {
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    color: #5A5A7A;
    margin-bottom: 24px;
}
.fancy-divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, #1E1E2E, transparent);
    margin: 40px 0;
}
.candidate-info {
    background: #0F0F18;
    border: 1px solid #1E1E2E;
    border-radius: 10px;
    padding: 14px 20px;
    font-family: 'DM Mono', monospace;
    font-size: 13px;
    color: #A0A0C0;
    margin-bottom: 24px;
}
.stButton > button {
    background: linear-gradient(135deg, #7C6FFF, #FF6B9D) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 13px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    padding: 14px 32px !important;
    font-weight: 500 !important;
    width: 100% !important;
}
.stProgress > div > div {
    background: linear-gradient(90deg, #7C6FFF, #FF6B9D) !important;
    border-radius: 4px !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #5A5A7A;
}
[data-testid="stTabs"] [aria-selected="true"] {
    color: #7C6FFF !important;
    border-bottom-color: #7C6FFF !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Session State Init
# ─────────────────────────────────────────────
if "file_bytes" not in st.session_state:
    st.session_state.file_bytes = None
if "analyze_result" not in st.session_state:
    st.session_state.analyze_result = None
if "all_roles_result" not in st.session_state:
    st.session_state.all_roles_result = None
if "roadmap_result" not in st.session_state:
    st.session_state.roadmap_result = None
if "selected_role" not in st.session_state:
    st.session_state.selected_role = None


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
def score_color(score):
    if score >= 85: return "#00E676"
    if score >= 70: return "#69F0AE"
    if score >= 55: return "#FFD740"
    if score >= 40: return "#FF9800"
    return "#FF5252"

def render_skill_chips(skills, kind="matched"):
    css_class = f"skill-chip-{kind}"
    chips_html = "".join(f"<span class='{css_class}'>{s}</span>" for s in skills)
    st.markdown(chips_html, unsafe_allow_html=True)

def radar_chart(all_skills, matched_skills, title=""):
    if not all_skills:
        return None
    values = [1 if s in matched_skills else 0 for s in all_skills]
    all_skills_closed = all_skills + [all_skills[0]]
    values_closed = values + [values[0]]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=all_skills_closed,
        fill='toself',
        fillcolor='rgba(124, 111, 255, 0.15)',
        line=dict(color='#7C6FFF', width=2),
        name="Your Skills"
    ))
    fig.update_layout(
        polar=dict(
            bgcolor='#0A0A0F',
            radialaxis=dict(visible=True, range=[0, 1], tickfont=dict(color='#5A5A7A'), gridcolor='#1E1E2E'),
            angularaxis=dict(tickfont=dict(color='#A0A0C0', size=11), gridcolor='#1E1E2E'),
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        showlegend=False,
        margin=dict(t=40, b=40, l=60, r=60),
        title=dict(text=title, font=dict(color='#5A5A7A', size=12, family='DM Mono'), x=0.5)
    )
    return fig

def multi_role_bar_chart(ranked_results):
    roles = [r["icon"] + " " + r["role"] for r in ranked_results]
    scores = [r["match_score"] for r in ranked_results]
    colors = [score_color(s) for s in scores]
    fig = go.Figure(go.Bar(
        x=scores, y=roles, orientation='h',
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{s}%" for s in scores],
        textposition='outside',
        textfont=dict(family='DM Mono', size=11, color='#A0A0C0'),
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(range=[0, 110], showgrid=True, gridcolor='#1E1E2E', tickfont=dict(color='#5A5A7A'), showticklabels=False),
        yaxis=dict(tickfont=dict(color='#E8E8F0', size=12, family='DM Sans'), autorange='reversed'),
        margin=dict(t=10, b=10, l=20, r=60),
        height=max(300, len(roles) * 45),
        bargap=0.35,
    )
    return fig

def fetch_roles():
    try:
        r = requests.get(f"{BACKEND_URL}/roles", timeout=5)
        if r.status_code == 200:
            return r.json().get("roles", [])
    except:
        pass
    return []


# ─────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────
st.markdown("""
<div style='padding: 48px 0 24px 0;'>
    <div class='hero-title'>ResumeLens</div>
    <div class='hero-subtitle'>AI · Skill Gap Analyzer · v2.0</div>
    <div class='accent-line'></div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Upload + Controls
# ─────────────────────────────────────────────
roles_data = fetch_roles()
role_titles = [r["title"] if isinstance(r, dict) else r for r in roles_data]

col_upload, col_role, col_btn = st.columns([3, 2, 1])

with col_upload:
    uploaded_file = st.file_uploader("Upload Resume", type=["pdf"], label_visibility="collapsed")
    if not uploaded_file:
        st.markdown("<div style='font-family:DM Mono;font-size:12px;color:#5A5A7A;margin-top:-8px;'>Drop your PDF resume here</div>", unsafe_allow_html=True)

with col_role:
    if role_titles:
        selected_role = st.selectbox("Target Role", role_titles, label_visibility="collapsed", key="main_role_select")
    else:
        selected_role = None
        st.warning("Backend unavailable. Start the FastAPI server.")

with col_btn:
    analyze_clicked = st.button("⬡ Analyze", key="analyze_btn")

st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# On Analyze click — fetch and store in session
# ─────────────────────────────────────────────
if analyze_clicked:
    if not uploaded_file:
        st.error("Please upload a resume PDF.")
    elif not selected_role:
        st.error("No roles available.")
    else:
        st.session_state.file_bytes = uploaded_file.getvalue()
        st.session_state.selected_role = selected_role
        st.session_state.roadmap_result = None  # reset roadmap on new analysis

        file_bytes = st.session_state.file_bytes

        with st.spinner("Analyzing your resume..."):
            # ── /analyze ──
            try:
                resp = requests.post(
                    f"{BACKEND_URL}/analyze",
                    files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                    data={"job_role": selected_role},
                    timeout=60
                )
                st.session_state.analyze_result = resp.json() if resp.status_code == 200 else None
            except Exception as e:
                st.error(f"Analyze error: {e}")

            # ── /analyze-all ──
            try:
                resp_all = requests.post(
                    f"{BACKEND_URL}/analyze-all",
                    files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                    timeout=120
                )
                st.session_state.all_roles_result = resp_all.json() if resp_all.status_code == 200 else None
            except Exception as e:
                st.error(f"Analyze-all error: {e}")

# ─────────────────────────────────────────────
# Display Results (persisted in session_state)
# ─────────────────────────────────────────────
if st.session_state.analyze_result:
    result = st.session_state.analyze_result
    data_all = st.session_state.all_roles_result
    file_bytes = st.session_state.file_bytes
    selected_role = st.session_state.selected_role

    tab1, tab2, tab3 = st.tabs(["📊  Role Analysis", "🏆  Best Job Match", "🗺️  AI Roadmap"])

    # ═══════════════════════════════════════
    # TAB 1 — Single Role Deep Analysis
    # ═══════════════════════════════════════
    with tab1:
        score = result["match_score"]
        tier = result.get("tier", {})
        matched = result["matched_skills"]
        missing = result["missing_skills"]
        candidate = result.get("candidate", {})

        if candidate.get("name") or candidate.get("email"):
            name = candidate.get("name", "Unknown")
            email = candidate.get("email", "")
            st.markdown(
                f"<div class='candidate-info'>👤 &nbsp;<strong>{name}</strong>"
                + (f" &nbsp;·&nbsp; {email}" if email else "")
                + "</div>",
                unsafe_allow_html=True
            )

        col_score, col_meta = st.columns([1, 2])
        with col_score:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            color = score_color(score)
            st.markdown(f"""
            <div class='score-ring'>
                <div class='card-title'>Match Score</div>
                <div class='score-number' style='color:{color}'>{score}<span style='font-size:36px'>%</span></div>
                <div class='score-label'>{selected_role}</div>
                <div style='margin-top:12px;'>
                    <span class='tier-badge' style='background:rgba(124,111,255,0.1);border:1px solid rgba(124,111,255,0.3);color:#A08FFF;'>
                        {tier.get('emoji','')}&nbsp; {tier.get('tier','—')}
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
            st.progress(score / 100)

        with col_meta:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title'>Matched Skills</div>", unsafe_allow_html=True)
            if matched:
                render_skill_chips(matched, "matched")
            else:
                st.markdown("<span style='color:#5A5A7A;font-size:13px;'>No matching skills detected.</span>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title'>Skills Gap</div>", unsafe_allow_html=True)
            if missing:
                render_skill_chips(missing, "missing")
            else:
                st.markdown("<span style='color:#00E676;font-size:13px;'>🎉 No skill gaps detected!</span>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
        st.markdown("<div class='section-header'>Skill Coverage Radar</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-sub'>Visualizing your skill footprint against role requirements</div>", unsafe_allow_html=True)

        all_skills = matched + missing
        if all_skills:
            fig = radar_chart(all_skills, matched, f"{selected_role} — Skill Coverage")
            st.plotly_chart(fig, width='stretch')

        st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3)
        m1.metric("Skills Matched", len(matched))
        m2.metric("Skills Missing", len(missing))
        m3.metric("Weighted Score", f"{result.get('weighted_matched',0)} / {result.get('total_weight',0)}")

    # ═══════════════════════════════════════
    # TAB 2 — Best Job Predictor
    # ═══════════════════════════════════════
    with tab2:
        if not data_all:
            st.error("Could not load multi-role results.")
        else:
            best = data_all.get("best_match")
            all_roles = data_all.get("all_roles", [])

            if best:
                bcolor = score_color(best["match_score"])
                st.markdown(f"""
                <div class='card' style='border-color: rgba(124,111,255,0.4);'>
                    <div class='card-title'>⭐  Best Career Match</div>
                    <div style='display:flex;align-items:center;gap:24px;'>
                        <div style='font-size:56px;'>{best.get('icon','')}</div>
                        <div>
                            <div style='font-family:Playfair Display,serif;font-size:36px;font-weight:700;color:#E8E8F0'>{best['role']}</div>
                            <div style='font-family:DM Mono,monospace;font-size:11px;letter-spacing:2px;color:#5A5A7A;text-transform:uppercase;margin-top:4px;'>{best.get('category','')}</div>
                            <div style='font-family:DM Sans,sans-serif;font-size:13px;color:#A0A0C0;margin-top:8px;'>{best.get('description','')}</div>
                        </div>
                        <div style='margin-left:auto;text-align:right;'>
                            <div style='font-family:Playfair Display,serif;font-size:64px;font-weight:900;color:{bcolor};line-height:1;'>{best['match_score']}<span style='font-size:28px'>%</span></div>
                            <div style='font-family:DM Mono,monospace;font-size:11px;color:#5A5A7A;'>MATCH SCORE</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
            st.markdown("<div class='section-header'>All Roles Comparison</div>", unsafe_allow_html=True)
            st.markdown("<div class='section-sub'>Ranked by weighted skill match score</div>", unsafe_allow_html=True)

            if all_roles:
                fig_bar = multi_role_bar_chart(all_roles)
                st.plotly_chart(fig_bar, width='stretch')

            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
            st.markdown("<div class='section-header'>Detailed Rankings</div>", unsafe_allow_html=True)
            st.markdown("<div class='section-sub'>Click to expand each role's skill breakdown</div>", unsafe_allow_html=True)

            for i, role in enumerate(all_roles):
                with st.expander(f"{role.get('icon','')}  #{i+1}  {role['role']}  ·  {role['match_score']}%  ·  {role.get('tier', {}).get('tier','')}"):
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown("<div style='font-family:DM Mono;font-size:12px;color:#5A5A7A;margin-bottom:8px;'>MATCHED</div>", unsafe_allow_html=True)
                        if role["matched_skills"]:
                            render_skill_chips(role["matched_skills"], "matched")
                        else:
                            st.write("None")
                    with c2:
                        st.markdown("<div style='font-family:DM Mono;font-size:12px;color:#5A5A7A;margin-bottom:8px;'>MISSING</div>", unsafe_allow_html=True)
                        if role["missing_skills"]:
                            render_skill_chips(role["missing_skills"], "missing")
                        else:
                            st.markdown("<span style='color:#00E676'>None — perfect match!</span>", unsafe_allow_html=True)
                    st.progress(role["match_score"] / 100)
                    st.caption(f"Core coverage: {role['core_matched']}/{role['core_total']}  ·  Weighted: {role['weighted_matched']}/{role['total_weight']}")

    # ═══════════════════════════════════════
    # TAB 3 — AI Roadmap
    # ═══════════════════════════════════════
    with tab3:
        st.markdown("""
        <div style='margin-bottom:24px;'>
            <div class='section-header'>AI Learning Roadmap</div>
            <div class='section-sub'>Personalized skill development plan powered by Gemini</div>
        </div>
        """, unsafe_allow_html=True)

        roadmap_role = st.selectbox(
            "Generate roadmap for role:",
            role_titles,
            index=role_titles.index(selected_role) if selected_role in role_titles else 0,
            key="roadmap_role_select"
        )

        user_question = st.text_input(
            "Ask anything (keeps tokens low!):",
            placeholder="e.g. What should I learn first? Give me a 3 month plan.",
            key="user_roadmap_question"
        )

        gen_roadmap = st.button("⬡ Generate Roadmap", key="gen_roadmap_btn")

        if gen_roadmap:
            with st.spinner("Gemini is crafting your personalized roadmap..."):
                try:
                    resp_rm = requests.post(
                        f"{BACKEND_URL}/roadmap",
                        files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                        data={"job_role": roadmap_role, "user_question": user_question},
                        timeout=120
                    )
                    if resp_rm.status_code != 200:
                        st.error(f"Roadmap generation failed: {resp_rm.text}")
                    else:
                        st.session_state.roadmap_result = resp_rm.json()
                except Exception as e:
                    st.error(f"Error: {e}")

        # Display roadmap if available
        if st.session_state.roadmap_result:
            rm_data = st.session_state.roadmap_result
            roadmap_text = rm_data.get("roadmap", "")
            rs = rm_data.get("match_score", 0)
            rc = score_color(rs)
            rr = rm_data.get("job_role", roadmap_role)

            st.markdown(f"""
            <div class='card' style='margin-bottom:24px;'>
                <div style='display:flex;justify-content:space-between;align-items:center;'>
                    <div>
                        <div class='card-title'>Current Standing</div>
                        <div style='font-family:Playfair Display,serif;font-size:24px;color:#E8E8F0;'>{rr}</div>
                    </div>
                    <div style='text-align:right;'>
                        <div style='font-family:Playfair Display,serif;font-size:48px;font-weight:900;color:{rc};'>{rs}<span style='font-size:20px'>%</span></div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if rm_data.get("missing_skills"):
                st.markdown("<div class='card-title' style='margin-bottom:12px;'>Skills to develop</div>", unsafe_allow_html=True)
                render_skill_chips(rm_data["missing_skills"], "missing")
                st.markdown("<br>", unsafe_allow_html=True)

            st.markdown("<div class='card'><div class='card-title'>Your Personalized Roadmap</div>", unsafe_allow_html=True)
            st.markdown(roadmap_text)
            st.markdown("</div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Empty State
# ─────────────────────────────────────────────
else:
    c1, c2, c3 = st.columns(3)
    features = [
        ("🔬", "Hybrid NLP Matching", "Combines regex exact-match with semantic sentence-transformer similarity for high recall."),
        ("🏆", "Best Job Predictor", "Automatically ranks all available roles by your skill fit — finds your perfect match."),
        ("🗺️", "AI Roadmap", "Gemini generates a personalized 90-day learning plan for your skill gaps."),
    ]
    for col, (icon, title, desc) in zip([c1, c2, c3], features):
        col.markdown(f"""
        <div class='card' style='text-align:center;min-height:180px;'>
            <div style='font-size:40px;margin-bottom:12px;'>{icon}</div>
            <div style='font-family:DM Mono,monospace;font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#7C6FFF;margin-bottom:8px;'>{title}</div>
            <div style='font-size:13px;color:#5A5A7A;line-height:1.6;'>{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div style='text-align:center;margin-top:60px;font-family:DM Mono,monospace;font-size:11px;letter-spacing:3px;color:#2A2A3A;text-transform:uppercase;'>
        Upload a resume to begin analysis
    </div>
    """, unsafe_allow_html=True)