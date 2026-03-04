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
if "benchmark_result" not in st.session_state:
    st.session_state.benchmark_result = None
# v3.0 new feature states
if "jd_match_result" not in st.session_state:
    st.session_state.jd_match_result = None
if "ats_result" not in st.session_state:
    st.session_state.ats_result = None
if "improve_result" not in st.session_state:
    st.session_state.improve_result = None
if "interview_result" not in st.session_state:
    st.session_state.interview_result = None
if "career_result" not in st.session_state:
    st.session_state.career_result = None
if "ontology_result" not in st.session_state:
    st.session_state.ontology_result = None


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

    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10 = st.tabs([
        "📊  Role Analysis",
        "🏆  Best Job Match",
        "🗺️  AI Roadmap",
        "⚔️  Benchmark",
        "📄  JD Match",
        "🤖  ATS Check",
        "✍️  Improve",
        "🎤  Interview",
        "🧭  Career Paths",
        "🧠  Ontology",
    ])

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

    # ═══════════════════════════════════════════════════════
    # TAB 4 — Multi-Resume Benchmark (Recruiter Mode)
    # ═══════════════════════════════════════════════════════
    with tab4:
        st.markdown("""
        <div style='margin-bottom:24px;'>
            <div class='section-header'>Multi-Resume Benchmark</div>
            <div class='section-sub'>Upload multiple candidate resumes — rank them head-to-head for any role</div>
        </div>
        """, unsafe_allow_html=True)

        bench_col1, bench_col2 = st.columns([3, 1])

        with bench_col1:
            bench_files = st.file_uploader(
                "Upload Candidate Resumes (up to 20 PDFs)",
                type=["pdf"],
                accept_multiple_files=True,
                key="bench_files",
                label_visibility="collapsed",
            )
            st.markdown(
                "<div style='font-family:DM Mono;font-size:12px;color:#5A5A7A;margin-top:-8px;'>Drop multiple PDF resumes here — each file = one candidate</div>",
                unsafe_allow_html=True,
            )

        with bench_col2:
            bench_role = st.selectbox(
                "Benchmark Role",
                role_titles,
                index=role_titles.index(selected_role) if selected_role in role_titles else 0,
                key="bench_role_select",
            )

        run_bench = st.button("⬡ Run Benchmark", key="run_bench_btn")

        if run_bench:
            if not bench_files:
                st.error("Upload at least one resume PDF.")
            else:
                with st.spinner(f"Analyzing {len(bench_files)} resume(s) against '{bench_role}'…"):
                    try:
                        multi_files = [
                            ("files", (f.name, f.getvalue(), "application/pdf"))
                            for f in bench_files
                        ]
                        resp_bench = requests.post(
                            f"{BACKEND_URL}/benchmark",
                            files=multi_files,
                            data={"job_role": bench_role},
                            timeout=300,
                        )
                        if resp_bench.status_code == 200:
                            st.session_state.benchmark_result = resp_bench.json()
                        else:
                            st.error(f"Benchmark failed: {resp_bench.text}")
                    except Exception as e:
                        st.error(f"Benchmark error: {e}")

        # ── Display benchmark results ──
        if st.session_state.benchmark_result:
            bd = st.session_state.benchmark_result
            ranked = bd.get("ranked_candidates", [])
            winner = bd.get("winner")
            b_role = bd.get("job_role", bench_role)

            if not ranked:
                st.warning("No candidates to display.")
            else:
                # Winner spotlight
                if winner:
                    wc = score_color(winner["match_score"])
                    medal = "🥇"
                    st.markdown(f"""
                    <div class='card' style='border-color:rgba(255,215,0,0.4);margin-bottom:28px;'>
                        <div class='card-title'>⭐  Top Candidate — {b_role}</div>
                        <div style='display:flex;align-items:center;gap:24px;flex-wrap:wrap;'>
                            <div style='font-size:52px;'>{medal}</div>
                            <div style='flex:1;min-width:160px;'>
                                <div style='font-family:Playfair Display,serif;font-size:30px;font-weight:700;color:#E8E8F0;'>
                                    {winner['candidate_name']}
                                </div>
                                <div style='font-family:DM Mono,monospace;font-size:11px;color:#5A5A7A;letter-spacing:2px;margin-top:4px;'>
                                    {winner.get('candidate_email','') or winner['filename']}
                                </div>
                                <div style='margin-top:10px;'>
                                    {''.join(f"<span class='skill-chip-matched'>{s}</span>" for s in winner.get('strengths', []))}
                                </div>
                            </div>
                            <div style='text-align:right;'>
                                <div style='font-family:Playfair Display,serif;font-size:64px;font-weight:900;color:{wc};line-height:1;'>
                                    {winner['match_score']}<span style='font-size:26px'>%</span>
                                </div>
                                <div style='font-family:DM Mono,monospace;font-size:11px;color:#5A5A7A;'>MATCH SCORE</div>
                                <div style='font-family:DM Mono,monospace;font-size:11px;color:{wc};margin-top:4px;'>
                                    {winner.get('tier',{}).get('emoji','')} {winner.get('tier',{}).get('tier','')}
                                </div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
                st.markdown("<div class='section-header'>Candidate Leaderboard</div>", unsafe_allow_html=True)
                st.markdown("<div class='section-sub'>Sorted by weighted skill match — core skills weighted 2×</div>", unsafe_allow_html=True)

                # Leaderboard bar chart
                cand_labels = []
                cand_scores = []
                cand_colors = []
                for c in ranked:
                    name_label = c["candidate_name"] if c["candidate_name"] != "Unknown" else c["filename"]
                    cand_labels.append(f"#{c['rank']} {name_label}")
                    cand_scores.append(c["match_score"])
                    cand_colors.append(score_color(c["match_score"]))

                import plotly.graph_objects as go
                fig_bench = go.Figure(go.Bar(
                    x=cand_scores,
                    y=cand_labels,
                    orientation="h",
                    marker=dict(color=cand_colors, line=dict(width=0)),
                    text=[f"{s}%" for s in cand_scores],
                    textposition="outside",
                    textfont=dict(family="DM Mono", size=11, color="#A0A0C0"),
                ))
                fig_bench.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    xaxis=dict(range=[0, 115], showgrid=True, gridcolor="#1E1E2E", showticklabels=False),
                    yaxis=dict(tickfont=dict(color="#E8E8F0", size=12, family="DM Sans"), autorange="reversed"),
                    margin=dict(t=10, b=10, l=20, r=60),
                    height=max(280, len(ranked) * 52),
                    bargap=0.3,
                )
                st.plotly_chart(fig_bench, width="stretch")

                st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
                st.markdown("<div class='section-header'>Detailed Breakdown</div>", unsafe_allow_html=True)
                st.markdown("<div class='section-sub'>Expand each candidate for full skill analysis</div>", unsafe_allow_html=True)

                medals = ["🥇", "🥈", "🥉"]

                for c in ranked:
                    rank = c["rank"]
                    medal_icon = medals[rank - 1] if rank <= 3 else f"#{rank}"
                    cname = c["candidate_name"] if c["candidate_name"] != "Unknown" else c["filename"]
                    cscore = c["match_score"]
                    ctier_label = c.get("tier", {}).get("tier", "")
                    ctier_emoji = c.get("tier", {}).get("emoji", "")
                    ccolor = score_color(cscore)

                    with st.expander(f"{medal_icon}  {cname}  ·  {cscore}%  ·  {ctier_emoji} {ctier_label}"):
                        hdr_col, score_col = st.columns([3, 1])

                        with hdr_col:
                            if c.get("candidate_email"):
                                st.markdown(
                                    f"<div class='candidate-info'>✉️ &nbsp;{c['candidate_email']} &nbsp;·&nbsp; 📄 {c['filename']}</div>",
                                    unsafe_allow_html=True,
                                )
                            st.markdown(
                                f"<div style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-bottom:6px;'>CORE COVERAGE: {c['core_matched']}/{c['core_total']} · WEIGHTED: {c['weighted_matched']}/{c['total_weight']}</div>",
                                unsafe_allow_html=True,
                            )

                        with score_col:
                            st.markdown(
                                f"<div style='text-align:right;font-family:Playfair Display,serif;font-size:42px;font-weight:900;color:{ccolor};line-height:1;'>{cscore}<span style='font-size:18px'>%</span></div>",
                                unsafe_allow_html=True,
                            )

                        st.progress(cscore / 100)

                        sk_col1, sk_col2 = st.columns(2)
                        with sk_col1:
                            st.markdown("<div style='font-family:DM Mono;font-size:12px;color:#5A5A7A;margin-bottom:8px;'>✅ MATCHED SKILLS</div>", unsafe_allow_html=True)
                            if c["matched_skills"]:
                                render_skill_chips(c["matched_skills"], "matched")
                            else:
                                st.markdown("<span style='color:#5A5A7A;font-size:13px;'>No skills matched.</span>", unsafe_allow_html=True)

                        with sk_col2:
                            st.markdown("<div style='font-family:DM Mono;font-size:12px;color:#5A5A7A;margin-bottom:8px;'>❌ MISSING SKILLS</div>", unsafe_allow_html=True)
                            if c["missing_skills"]:
                                render_skill_chips(c["missing_skills"], "missing")
                            else:
                                st.markdown("<span style='color:#00E676;font-size:13px;'>🎉 Full coverage!</span>", unsafe_allow_html=True)

                        # Mini radar per candidate
                        all_s = c["matched_skills"] + c["missing_skills"]
                        if all_s:
                            mini_fig = radar_chart(all_s, c["matched_skills"], f"{cname} — Skill Radar")
                            st.plotly_chart(mini_fig, width="stretch", key=f"bench_radar_{rank}")

    # ═══════════════════════════════════════════════════════════
    # TAB 5 — JD Match (RAG-based Resume vs Job Description)
    # ═══════════════════════════════════════════════════════════
    with tab5:
        st.markdown("""
        <div style='margin-bottom:24px;'>
            <div class='section-header'>Job Description Match</div>
            <div class='section-sub'>Paste any job description — RAG pipeline retrieves your most relevant resume sections and scores compatibility</div>
        </div>
        """, unsafe_allow_html=True)

        jd_text_input = st.text_area(
            "Paste Job Description here:",
            height=200,
            placeholder="Paste the full job description text here...",
            key="jd_text_area",
        )
        run_jd = st.button("⬡ Analyze JD Match", key="run_jd_btn")

        if run_jd:
            if not jd_text_input.strip():
                st.error("Please paste a job description.")
            else:
                with st.spinner("Running RAG pipeline…"):
                    try:
                        resp_jd = requests.post(
                            f"{BACKEND_URL}/jd-match",
                            files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                            data={"jd_text": jd_text_input},
                            timeout=120,
                        )
                        if resp_jd.status_code == 200:
                            st.session_state.jd_match_result = resp_jd.json()
                        else:
                            st.error(f"JD Match error: {resp_jd.text}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        if st.session_state.jd_match_result:
            jd = st.session_state.jd_match_result
            jd_score = jd.get("match_score", 0)
            jd_color = score_color(jd_score)

            jc1, jc2 = st.columns([1, 2])
            with jc1:
                st.markdown(f"""
                <div class='card' style='text-align:center;'>
                    <div class='card-title'>RAG Match Score</div>
                    <div class='score-number' style='color:{jd_color}'>{jd_score}<span style='font-size:32px'>%</span></div>
                    <div class='score-label' style='margin-top:8px;'>vs Job Description</div>
                </div>
                """, unsafe_allow_html=True)

            with jc2:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>Analysis Explanation</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='font-size:14px;color:#C0C0D8;line-height:1.7;'>{jd.get('explanation','')}</div>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
            jd_col1, jd_col2 = st.columns(2)

            with jd_col1:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>✅ Matched JD Requirements</div>", unsafe_allow_html=True)
                matched_reqs = jd.get("matched_requirements", [])
                if matched_reqs:
                    for req in matched_reqs[:6]:
                        st.markdown(f"<div style='font-size:13px;color:#69F0AE;padding:4px 0;border-bottom:1px solid #1E1E2E;'>✓ {req}</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#5A5A7A;font-size:13px;'>No clear matches found.</span>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            with jd_col2:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>❌ Unmatched JD Requirements</div>", unsafe_allow_html=True)
                unmatched_reqs = jd.get("unmatched_requirements", [])
                if unmatched_reqs:
                    for req in unmatched_reqs[:6]:
                        st.markdown(f"<div style='font-size:13px;color:#FF5252;padding:4px 0;border-bottom:1px solid #1E1E2E;'>✗ {req}</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#00E676;font-size:13px;'>All requirements matched!</span>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
            st.markdown("<div class='section-header'>Top Retrieved Resume Sections</div>", unsafe_allow_html=True)
            st.markdown("<div class='section-sub'>Most relevant resume passages retrieved by the RAG pipeline</div>", unsafe_allow_html=True)
            for i, section in enumerate(jd.get("matched_sections", []), 1):
                st.markdown(f"""
                <div class='card' style='margin-bottom:10px;'>
                    <div class='card-title'>Section {i}</div>
                    <div style='font-size:13px;color:#A0A0C0;line-height:1.7;font-family:DM Mono,monospace;'>{section}</div>
                </div>
                """, unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════
    # TAB 6 — ATS Compatibility Checker
    # ═══════════════════════════════════════════════════════════
    with tab6:
        st.markdown("""
        <div style='margin-bottom:24px;'>
            <div class='section-header'>ATS Compatibility Check</div>
            <div class='section-sub'>Simulate how an Applicant Tracking System scans your resume — fix issues before applying</div>
        </div>
        """, unsafe_allow_html=True)

        ats_jd = st.text_area(
            "Optional: paste Job Description for keyword analysis",
            height=120,
            placeholder="Paste JD here for keyword density scoring (optional)…",
            key="ats_jd_input",
        )
        run_ats = st.button("⬡ Run ATS Check", key="run_ats_btn")

        if run_ats:
            with st.spinner("Scanning resume for ATS compatibility…"):
                try:
                    resp_ats = requests.post(
                        f"{BACKEND_URL}/ats-check",
                        files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                        data={"jd_text": ats_jd},
                        timeout=60,
                    )
                    if resp_ats.status_code == 200:
                        st.session_state.ats_result = resp_ats.json()
                    else:
                        st.error(f"ATS check error: {resp_ats.text}")
                except Exception as e:
                    st.error(f"Error: {e}")

        if st.session_state.ats_result:
            ats = st.session_state.ats_result
            ats_score = ats.get("ats_score", 0)
            ats_color = score_color(ats_score)

            ac1, ac2, ac3 = st.columns(3)
            with ac1:
                st.markdown(f"""
                <div class='card' style='text-align:center;'>
                    <div class='card-title'>ATS Score</div>
                    <div class='score-number' style='color:{ats_color}'>{ats_score}<span style='font-size:28px'>%</span></div>
                </div>
                """, unsafe_allow_html=True)
            with ac2:
                length_info = ats.get("length_info", {})
                st.markdown(f"""
                <div class='card' style='text-align:center;'>
                    <div class='card-title'>Word Count</div>
                    <div style='font-family:Playfair Display,serif;font-size:48px;font-weight:900;color:#7C6FFF;'>{length_info.get('word_count', '—')}</div>
                    <div class='score-label'>~{length_info.get('estimated_pages','?')} pages</div>
                </div>
                """, unsafe_allow_html=True)
            with ac3:
                kd = ats.get("keyword_density", {})
                kd_score = kd.get("density_score", 0)
                kd_color = score_color(kd_score) if kd_score else "#5A5A7A"
                st.markdown(f"""
                <div class='card' style='text-align:center;'>
                    <div class='card-title'>Keyword Density</div>
                    <div style='font-family:Playfair Display,serif;font-size:48px;font-weight:900;color:{kd_color};'>{kd_score}<span style='font-size:22px'>%</span></div>
                    <div class='score-label'>vs JD keywords</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)

            sec_col, issue_col = st.columns(2)
            with sec_col:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>Section Detection</div>", unsafe_allow_html=True)
                for sec, found in ats.get("sections_found", {}).items():
                    icon = "✅" if found else "❌"
                    color = "#69F0AE" if found else "#FF5252"
                    st.markdown(f"<div style='font-size:13px;color:{color};padding:3px 0;'>{icon} {sec.title()}</div>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            with issue_col:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>Issues Detected</div>", unsafe_allow_html=True)
                all_issues = ats.get("all_issues", [])
                if all_issues:
                    for issue in all_issues:
                        st.markdown(f"<div style='font-size:12px;color:#FF9800;padding:4px 0;border-bottom:1px solid #1E1E2E;'>⚠ {issue}</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#00E676;font-size:13px;'>No issues detected!</span>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
            st.markdown("<div class='section-header'>Improvement Suggestions</div>", unsafe_allow_html=True)
            for sug in ats.get("suggestions", []):
                st.markdown(f"""
                <div style='background:#13131A;border:1px solid #1E1E2E;border-left:3px solid #7C6FFF;
                     border-radius:8px;padding:12px 16px;margin-bottom:8px;
                     font-size:13px;color:#C0C0D8;line-height:1.6;'>
                    💡 {sug}
                </div>
                """, unsafe_allow_html=True)

            # Action verb analysis
            av = ats.get("action_verb_analysis", {})
            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
            av1, av2 = st.columns(2)
            with av1:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>💪 Strong Verbs Found</div>", unsafe_allow_html=True)
                strong = av.get("strong_verbs_present", [])
                if strong:
                    render_skill_chips(strong[:10], "matched")
                else:
                    st.markdown("<span style='color:#5A5A7A;font-size:13px;'>None detected.</span>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
            with av2:
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title'>⚠ Weak Phrases Found</div>", unsafe_allow_html=True)
                weak_p = av.get("weak_phrases", [])
                if weak_p:
                    render_skill_chips(weak_p[:6], "missing")
                else:
                    st.markdown("<span style='color:#00E676;font-size:13px;'>None! Great use of action verbs.</span>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════
    # TAB 7 — Resume Improvement Suggestions
    # ═══════════════════════════════════════════════════════════
    with tab7:
        st.markdown("""
        <div style='margin-bottom:24px;'>
            <div class='section-header'>Resume Improver</div>
            <div class='section-sub'>AI rewrites your weak bullet points with strong action verbs and quantified impact</div>
        </div>
        """, unsafe_allow_html=True)

        run_improve = st.button("⬡ Analyze & Improve My Resume", key="run_improve_btn")

        if run_improve:
            with st.spinner("Identifying weak bullet points and rewriting them…"):
                try:
                    resp_imp = requests.post(
                        f"{BACKEND_URL}/improve",
                        files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                        timeout=120,
                    )
                    if resp_imp.status_code == 200:
                        st.session_state.improve_result = resp_imp.json()
                    else:
                        st.error(f"Improve error: {resp_imp.text}")
                except Exception as e:
                    st.error(f"Error: {e}")

        if st.session_state.improve_result:
            imp = st.session_state.improve_result
            quality = imp.get("overall_quality", "—")
            quality_colors = {"Strong": "#00E676", "Good": "#69F0AE", "Needs Work": "#FFD740", "Weak": "#FF5252"}
            qcolor = quality_colors.get(quality, "#A0A0C0")

            im1, im2, im3 = st.columns(3)
            im1.markdown(f"""
            <div class='card' style='text-align:center;'>
                <div class='card-title'>Overall Quality</div>
                <div style='font-family:Playfair Display,serif;font-size:42px;font-weight:700;color:{qcolor};'>{quality}</div>
            </div>
            """, unsafe_allow_html=True)
            im2.markdown(f"""
            <div class='card' style='text-align:center;'>
                <div class='card-title'>Bullets Analyzed</div>
                <div style='font-family:Playfair Display,serif;font-size:42px;font-weight:700;color:#7C6FFF;'>{imp.get('total_bullets_analyzed', 0)}</div>
            </div>
            """, unsafe_allow_html=True)
            im3.markdown(f"""
            <div class='card' style='text-align:center;'>
                <div class='card-title'>Weak Bullets</div>
                <div style='font-family:Playfair Display,serif;font-size:42px;font-weight:700;color:#FF9800;'>{imp.get('weak_count', 0)}</div>
            </div>
            """, unsafe_allow_html=True)

            generic = imp.get("generic_phrases_found", [])
            if generic:
                st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
                st.markdown("<div class='card-title' style='margin-bottom:8px;'>⚠ Generic Phrases to Remove</div>", unsafe_allow_html=True)
                render_skill_chips(generic, "missing")

            improvements = imp.get("improvements", [])
            if improvements:
                st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
                st.markdown("<div class='section-header'>Rewritten Bullet Points</div>", unsafe_allow_html=True)
                st.markdown("<div class='section-sub'>Original → AI-improved version</div>", unsafe_allow_html=True)

                for item in improvements:
                    method_badge = "🤖 AI" if item.get("method") == "llm" else "📐 Rule"
                    st.markdown(f"""
                    <div class='card' style='margin-bottom:12px;'>
                        <div style='display:flex;justify-content:space-between;align-items:flex-start;gap:16px;'>
                            <div style='flex:1;'>
                                <div style='font-family:DM Mono,monospace;font-size:10px;color:#5A5A7A;letter-spacing:2px;margin-bottom:6px;'>ORIGINAL</div>
                                <div style='font-size:13px;color:#FF5252;line-height:1.6;text-decoration:line-through;opacity:0.7;'>{item['original']}</div>
                            </div>
                            <div style='font-size:20px;padding-top:18px;color:#5A5A7A;'>→</div>
                            <div style='flex:1;'>
                                <div style='font-family:DM Mono,monospace;font-size:10px;color:#5A5A7A;letter-spacing:2px;margin-bottom:6px;'>IMPROVED &nbsp;<span style='color:#7C6FFF;'>{method_badge}</span></div>
                                <div style='font-size:13px;color:#69F0AE;line-height:1.6;'>{item['improved']}</div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════
    # TAB 8 — Interview Question Generator
    # ═══════════════════════════════════════════════════════════
    with tab8:
        st.markdown("""
        <div style='margin-bottom:24px;'>
            <div class='section-header'>Interview Prep</div>
            <div class='section-sub'>AI-generated technical, project, and behavioral questions based on your resume</div>
        </div>
        """, unsafe_allow_html=True)

        iq_role = st.selectbox(
            "Generate questions for role:",
            role_titles,
            index=role_titles.index(selected_role) if selected_role in role_titles else 0,
            key="iq_role_select",
        )
        run_iq = st.button("⬡ Generate Interview Questions", key="run_iq_btn")

        if run_iq:
            with st.spinner("Generating personalized interview questions…"):
                try:
                    resp_iq = requests.post(
                        f"{BACKEND_URL}/interview",
                        files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                        data={"job_role": iq_role},
                        timeout=120,
                    )
                    if resp_iq.status_code == 200:
                        st.session_state.interview_result = resp_iq.json()
                    else:
                        st.error(f"Interview gen error: {resp_iq.text}")
                except Exception as e:
                    st.error(f"Error: {e}")

        if st.session_state.interview_result:
            iq = st.session_state.interview_result
            source_label = "🤖 AI Generated" if iq.get("source") == "llm" else "📐 Rule-Based"

            skills_used = iq.get("skills_used", [])
            projects_det = iq.get("projects_detected", [])

            if skills_used:
                st.markdown(f"<div style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-bottom:8px;'>SKILLS USED TO GENERATE QUESTIONS · {source_label}</div>", unsafe_allow_html=True)
                render_skill_chips(skills_used, "matched")
                st.markdown("<br>", unsafe_allow_html=True)

            iq_tabs = st.tabs(["⚙️ Technical", "🏗️ Project Deep-Dive", "🧩 Behavioral"])

            with iq_tabs[0]:
                for i, q in enumerate(iq.get("technical", []), 1):
                    st.markdown(f"""
                    <div style='background:#13131A;border:1px solid #1E1E2E;border-left:3px solid #7C6FFF;
                         border-radius:8px;padding:12px 16px;margin-bottom:8px;font-size:14px;color:#E8E8F0;line-height:1.6;'>
                        <span style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-right:10px;'>Q{i}</span>{q}
                    </div>
                    """, unsafe_allow_html=True)

            with iq_tabs[1]:
                if projects_det:
                    st.markdown(f"<div style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-bottom:12px;'>Projects detected: {', '.join(projects_det)}</div>", unsafe_allow_html=True)
                for i, q in enumerate(iq.get("project", []), 1):
                    st.markdown(f"""
                    <div style='background:#13131A;border:1px solid #1E1E2E;border-left:3px solid #FF9F43;
                         border-radius:8px;padding:12px 16px;margin-bottom:8px;font-size:14px;color:#E8E8F0;line-height:1.6;'>
                        <span style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-right:10px;'>Q{i}</span>{q}
                    </div>
                    """, unsafe_allow_html=True)

            with iq_tabs[2]:
                for i, q in enumerate(iq.get("behavioral", []), 1):
                    st.markdown(f"""
                    <div style='background:#13131A;border:1px solid #1E1E2E;border-left:3px solid #FF6B9D;
                         border-radius:8px;padding:12px 16px;margin-bottom:8px;font-size:14px;color:#E8E8F0;line-height:1.6;'>
                        <span style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-right:10px;'>Q{i}</span>{q}
                    </div>
                    """, unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════
    # TAB 9 — Career Path Recommendations
    # ═══════════════════════════════════════════════════════════
    with tab9:
        st.markdown("""
        <div style='margin-bottom:24px;'>
            <div class='section-header'>Career Path Recommendations</div>
            <div class='section-sub'>Semantic + skill-overlap analysis reveals your strongest career trajectories</div>
        </div>
        """, unsafe_allow_html=True)

        run_career = st.button("⬡ Analyze Career Paths", key="run_career_btn")

        if run_career:
            with st.spinner("Scoring your profile against all career paths…"):
                try:
                    resp_career = requests.post(
                        f"{BACKEND_URL}/career",
                        files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                        timeout=180,
                    )
                    if resp_career.status_code == 200:
                        st.session_state.career_result = resp_career.json()
                    else:
                        st.error(f"Career analysis error: {resp_career.text}")
                except Exception as e:
                    st.error(f"Error: {e}")

        if st.session_state.career_result:
            cr = st.session_state.career_result
            top_rec = cr.get("top_recommendation")
            strengths = cr.get("resume_strengths", [])

            if strengths:
                st.markdown("<div class='card-title' style='margin-bottom:8px;'>Your Core Strengths</div>", unsafe_allow_html=True)
                render_skill_chips(strengths, "matched")
                st.markdown("<br>", unsafe_allow_html=True)

            if top_rec:
                top_color = score_color(top_rec["composite_score"])
                demand_colors = {"Explosive": "#FF6B9D", "Very High": "#00E676", "High": "#69F0AE"}
                dcolor = demand_colors.get(top_rec["demand"], "#FFD740")
                st.markdown(f"""
                <div class='card' style='border-color:rgba(124,111,255,0.4);margin-bottom:28px;'>
                    <div class='card-title'>🎯 Best Career Match</div>
                    <div style='display:flex;align-items:center;gap:24px;flex-wrap:wrap;'>
                        <div style='font-size:52px;'>{top_rec['icon']}</div>
                        <div style='flex:1;min-width:180px;'>
                            <div style='font-family:Playfair Display,serif;font-size:30px;font-weight:700;color:#E8E8F0;'>{top_rec['title']}</div>
                            <div style='font-family:DM Mono,monospace;font-size:11px;color:#5A5A7A;letter-spacing:2px;margin-top:4px;'>{top_rec['category']}</div>
                            <div style='font-size:13px;color:#A0A0C0;margin-top:6px;'>{top_rec['description']}</div>
                            <div style='margin-top:10px;font-family:DM Mono,monospace;font-size:12px;'>
                                <span style='color:#7C6FFF;margin-right:16px;'>💰 {top_rec['avg_salary']}</span>
                                <span style='color:{dcolor};'>📈 Demand: {top_rec['demand']}</span>
                            </div>
                        </div>
                        <div style='text-align:right;'>
                            <div style='font-family:Playfair Display,serif;font-size:64px;font-weight:900;color:{top_color};line-height:1;'>{top_rec['composite_score']}<span style='font-size:26px'>%</span></div>
                            <div style='font-family:DM Mono,monospace;font-size:11px;color:#5A5A7A;'>COMPOSITE SCORE</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
            st.markdown("<div class='section-header'>All Recommended Paths</div>", unsafe_allow_html=True)

            for path in cr.get("recommendations", []):
                pcolor = score_color(path["composite_score"])
                with st.expander(f"{path['icon']}  {path['title']}  ·  {path['composite_score']}%  ·  {path['demand']} Demand"):
                    pc1, pc2, pc3 = st.columns(3)
                    pc1.metric("Composite Score", f"{path['composite_score']}%")
                    pc2.metric("Skill Overlap", f"{path['skill_overlap']}%")
                    pc3.metric("Semantic Match", f"{path['semantic_score']}%")

                    st.progress(path["composite_score"] / 100)

                    gp1, gp2 = st.columns(2)
                    with gp1:
                        st.markdown("<div style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-bottom:6px;'>MATCHED CORE SKILLS</div>", unsafe_allow_html=True)
                        if path["matched_core"]:
                            render_skill_chips(path["matched_core"], "matched")
                        else:
                            st.markdown("<span style='color:#5A5A7A;font-size:12px;'>None matched</span>", unsafe_allow_html=True)

                    with gp2:
                        st.markdown("<div style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-bottom:6px;'>SKILL GAPS TO CLOSE</div>", unsafe_allow_html=True)
                        if path["skill_gaps"]:
                            render_skill_chips(path["skill_gaps"], "missing")
                        else:
                            st.markdown("<span style='color:#00E676;font-size:12px;'>No gaps!</span>", unsafe_allow_html=True)

                    st.markdown(f"<div style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-top:12px;margin-bottom:6px;'>GROWTH SKILLS TO LEARN NEXT</div>", unsafe_allow_html=True)
                    render_skill_chips(path["growth_path"], "matched")
                    st.markdown(f"<div style='font-family:DM Mono;font-size:12px;color:#7C6FFF;margin-top:10px;'>💰 Salary: {path['avg_salary']}</div>", unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════
    # TAB 10 — Skill Ontology Inference
    # ═══════════════════════════════════════════════════════════
    with tab10:
        st.markdown("""
        <div style='margin-bottom:24px;'>
            <div class='section-header'>Ontology Skill Inference</div>
            <div class='section-sub'>Detects implied skills from your experience — e.g. PyTorch + CNN proves Deep Learning even without the exact keyword</div>
        </div>
        """, unsafe_allow_html=True)

        ont_role = st.selectbox(
            "Analyze ontology for role:",
            role_titles,
            index=role_titles.index(selected_role) if selected_role in role_titles else 0,
            key="ont_role_select",
        )
        run_ont = st.button("⬡ Run Ontology Analysis", key="run_ont_btn")

        if run_ont:
            with st.spinner("Traversing skill knowledge graph…"):
                try:
                    resp_ont = requests.post(
                        f"{BACKEND_URL}/ontology",
                        files={"file": ("resume.pdf", file_bytes, "application/pdf")},
                        data={"job_role": ont_role},
                        timeout=120,
                    )
                    if resp_ont.status_code == 200:
                        st.session_state.ontology_result = resp_ont.json()
                    else:
                        st.error(f"Ontology error: {resp_ont.text}")
                except Exception as e:
                    st.error(f"Error: {e}")

        if st.session_state.ontology_result:
            ont = st.session_state.ontology_result
            inferred = ont.get("inferred_matches", [])
            gaps = ont.get("ontology_gaps", [])

            st.markdown(f"""
            <div class='card' style='margin-bottom:24px;'>
                <div class='card-title'>Ontology Summary</div>
                <div style='font-size:14px;color:#C0C0D8;line-height:1.7;'>{ont.get('summary','')}</div>
            </div>
            """, unsafe_allow_html=True)

            oc1, oc2 = st.columns(2)

            with oc1:
                st.markdown("<div class='section-header' style='font-size:20px;'>✅ Inferred Matches</div>", unsafe_allow_html=True)
                st.markdown("<div class='section-sub' style='margin-bottom:16px;'>Skills implied by your existing experience</div>", unsafe_allow_html=True)
                if inferred:
                    match_type_colors = {
                        "exact": "#00E676", "alias": "#69F0AE", "child": "#FFD740",
                        "implied": "#FF9800", "semantic": "#7C6FFF",
                    }
                    for item in inferred:
                        mtype = item.get("match_type", "semantic")
                        mcolor = match_type_colors.get(mtype, "#A0A0C0")
                        confidence_pct = round(item.get("confidence", 0) * 100)
                        st.markdown(f"""
                        <div class='card' style='margin-bottom:8px;padding:14px 18px;'>
                            <div style='display:flex;justify-content:space-between;align-items:center;'>
                                <div>
                                    <span style='font-family:DM Mono;font-size:13px;color:#E8E8F0;'>{item['skill']}</span>
                                    <span style='font-family:DM Mono;font-size:10px;color:{mcolor};margin-left:10px;background:rgba(124,111,255,0.1);padding:2px 8px;border-radius:8px;'>{mtype.upper()}</span>
                                </div>
                                <div style='font-family:DM Mono;font-size:12px;color:{mcolor};'>{confidence_pct}%</div>
                            </div>
                            <div style='font-family:DM Mono;font-size:11px;color:#5A5A7A;margin-top:4px;'>Evidence: {item.get('evidence','—')}</div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#5A5A7A;font-size:13px;'>No ontology inferences found for missing skills.</span>", unsafe_allow_html=True)

            with oc2:
                st.markdown("<div class='section-header' style='font-size:20px;'>❌ True Gaps</div>", unsafe_allow_html=True)
                st.markdown("<div class='section-sub' style='margin-bottom:16px;'>Skills with no detectable evidence in your resume</div>", unsafe_allow_html=True)
                if gaps:
                    render_skill_chips(gaps, "missing")
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("""
                    <div style='background:#13131A;border:1px solid #1E1E2E;border-left:3px solid #FF5252;
                         border-radius:8px;padding:12px 16px;font-size:13px;color:#A0A0C0;line-height:1.6;'>
                        💡 These are genuine skill gaps — not detectable through aliases, related technologies, or semantic similarity.
                        Consider adding them to your learning roadmap.
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#00E676;font-size:13px;'>🎉 No true gaps — all missing skills can be inferred from your experience!</span>", unsafe_allow_html=True)

            # Match type legend
            st.markdown("<hr class='fancy-divider'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title' style='margin-bottom:12px;'>Match Type Legend</div>", unsafe_allow_html=True)
            legend_items = [
                ("#00E676", "EXACT", "Keyword found verbatim in resume"),
                ("#69F0AE", "ALIAS", "Found via known synonym or abbreviation"),
                ("#FFD740", "CHILD", "A sub-skill of the required skill was found"),
                ("#FF9800", "IMPLIED", "A technology that implies this skill was found"),
                ("#7C6FFF", "SEMANTIC", "Detected via embedding similarity (≥38%)"),
            ]
            leg_cols = st.columns(len(legend_items))
            for col, (color, label, desc) in zip(leg_cols, legend_items):
                col.markdown(f"""
                <div style='text-align:center;'>
                    <div style='font-family:DM Mono;font-size:10px;color:{color};letter-spacing:1px;'>{label}</div>
                    <div style='font-size:11px;color:#5A5A7A;margin-top:4px;line-height:1.4;'>{desc}</div>
                </div>
                """, unsafe_allow_html=True)


else:
    st.markdown("""
    <div style='margin-bottom:32px;'>
        <div class='section-header' style='font-size:22px;'>Platform Features</div>
        <div class='section-sub'>Upload a resume to unlock all 10 AI-powered analysis tools</div>
    </div>
    """, unsafe_allow_html=True)
    features_all = [
        ("🔬", "Hybrid NLP Matching", "Regex + semantic embeddings for high-recall skill detection."),
        ("🏆", "Best Job Predictor", "Ranks all roles by weighted skill match score."),
        ("🗺️", "AI Roadmap", "LLM-generated 90-day learning plan for your skill gaps."),
        ("⚔️", "Benchmark", "Rank multiple candidates head-to-head for any role."),
        ("📄", "JD Match (RAG)", "Chunked embedding pipeline scores your resume vs any JD."),
        ("🤖", "ATS Checker", "Simulates ATS scanning — keyword density, structure, formatting."),
        ("✍️", "Resume Improver", "Rewrites weak bullets with strong verbs and quantified impact."),
        ("🎤", "Interview Prep", "Generates technical, project & behavioral interview questions."),
        ("🧭", "Career Paths", "Semantic + overlap scoring for 10 career trajectories."),
        ("🧠", "Skill Ontology", "Infers implied skills — PyTorch+CNN proves Deep Learning."),
    ]
    row1 = st.columns(5)
    row2 = st.columns(5)
    for col, (icon, title, desc) in zip(row1 + row2, features_all):
        col.markdown(f"""
        <div class='card' style='text-align:center;min-height:160px;'>
            <div style='font-size:32px;margin-bottom:10px;'>{icon}</div>
            <div style='font-family:DM Mono,monospace;font-size:10px;letter-spacing:2px;text-transform:uppercase;color:#7C6FFF;margin-bottom:6px;'>{title}</div>
            <div style='font-size:12px;color:#5A5A7A;line-height:1.5;'>{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div style='text-align:center;margin-top:60px;font-family:DM Mono,monospace;font-size:11px;letter-spacing:3px;color:#2A2A3A;text-transform:uppercase;'>
        Upload a resume to begin analysis
    </div>
    """, unsafe_allow_html=True)