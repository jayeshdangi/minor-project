"""Standalone data science portfolio."""

import streamlit as st

st.set_page_config(
    page_title="Your Name | Data Scientist",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
    :root {
        color-scheme: dark;
        --ink: #edf2ff;
        --muted: #a7b3c9;
        --accent: #6ee7c4;
        --panel: #121d30;
        --line: #25344d;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 82% 4%, rgba(32, 113, 123, .20), transparent 34rem),
            #0b1220;
        color: var(--ink);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stMainBlockContainer"] { max-width: 1160px; padding-top: 2rem; }
    h1, h2, h3 { color: var(--ink); letter-spacing: -.035em; }
    p, li, label, [data-testid="stCaptionContainer"] { color: var(--muted); }
    a { color: var(--accent) !important; }
    [data-testid="stRadio"] > div { gap: .45rem; }
    [data-testid="stRadio"] label {
        border: 1px solid var(--line);
        border-radius: 999px;
        padding: .35rem .8rem;
    }
    .eyebrow {
        color: var(--accent);
        font-size: .78rem;
        font-weight: 700;
        letter-spacing: .16em;
        text-transform: uppercase;
    }
    .hero-title {
        color: var(--ink);
        font-size: clamp(2.6rem, 7vw, 5.2rem);
        font-weight: 750;
        letter-spacing: -.065em;
        line-height: 1.02;
        margin: .55rem 0 1.15rem;
        max-width: 760px;
    }
    .hero-copy { font-size: 1.15rem; line-height: 1.75; max-width: 680px; }
    .surface {
        background: linear-gradient(145deg, rgba(20, 34, 54, .96), rgba(15, 25, 41, .96));
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 1.35rem 1.5rem;
        height: 100%;
    }
    .surface h3 { margin-top: .2rem; }
    .tag {
        display: inline-block;
        border: 1px solid #31515b;
        background: rgba(110, 231, 196, .08);
        color: var(--accent);
        border-radius: 999px;
        padding: .3rem .7rem;
        margin: .2rem .25rem .2rem 0;
        font-size: .85rem;
    }
    .section-label {
        border-top: 1px solid var(--line);
        margin-top: 2.5rem;
        padding-top: 1.5rem;
    }
    @media (max-width: 700px) {
        [data-testid="stMainBlockContainer"] { padding: 1rem 1rem 2rem; }
        .hero-copy { font-size: 1rem; }
        [data-testid="stRadio"] > div { flex-wrap: wrap; }
    }
</style>
    """,
    unsafe_allow_html=True,
)

nav = st.radio(
    "Portfolio navigation",
    ["Home", "Featured project", "About", "Contact"],
    horizontal=True,
    label_visibility="collapsed",
)

if nav == "Home":
    st.markdown(
        '<p class="eyebrow">Data science · Portfolio</p>', unsafe_allow_html=True
    )
    st.markdown(
        '<h1 class="hero-title">Turning data into clearer decisions.</h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="hero-copy">I’m <strong>Your Name</strong>, a data scientist '
        "interested in practical analysis, thoughtful experimentation, and tools "
        "that make complex patterns easier to understand.</p>",
        unsafe_allow_html=True,
    )
    st.caption("Replace the name and introduction with your own details.")

    st.markdown('<div class="section-label"></div>', unsafe_allow_html=True)
    st.markdown("## Featured work")
    project_col, details_col = st.columns([1.15, 0.85], gap="large")
    with project_col:
        st.markdown(
            """
<div class="surface">
  <p class="eyebrow">Python · Streamlit · AST</p>
  <h3>Code Plagiarism Detector</h3>
  <p>A review-support tool that compares Python submissions after normalizing
  identifiers, then combines token and syntax-structure similarity.</p>
  <span class="tag">Token analysis</span>
  <span class="tag">Syntax trees</span>
  <span class="tag">Human review</span>
</div>
            """,
            unsafe_allow_html=True,
        )
    with details_col:
        st.markdown("#### What it explores")
        st.markdown(
            "- Combining lexical and structural signals\n"
            "- Making pairwise comparisons easy to inspect\n"
            "- Treating scores as triage, never as a verdict"
        )
        st.markdown(
            "No benchmark figures or measured project outcomes are published "
            "in this repository."
        )
    st.markdown('<div class="section-label"></div>', unsafe_allow_html=True)
    st.markdown("### A practical, transparent approach")
    st.markdown(
        "**Python** · **Token patterns** · **AST structure** · **Human review**"
    )
    st.info("Choose **Featured project** above for the case study and demo launch command.")

elif nav == "Featured project":
    st.markdown("## Case study · Code Plagiarism Detector")
    st.markdown(
        "This repository contains a separate Streamlit app for comparing Python "
        "solutions. It makes similarity signals inspectable rather than presenting "
        "them as definitive judgments."
    )
    problem_col, approach_col, output_col = st.columns(3)
    with problem_col:
        st.markdown(
            """
<div class="surface">
  <p class="eyebrow">Problem</p>
  <h3>Manual comparison is hard to scale</h3>
  <p>Renamed variables and formatting changes can make copied solutions harder
  to spot by eye across many submissions.</p>
</div>
            """,
            unsafe_allow_html=True,
        )
    with approach_col:
        st.markdown(
            """
<div class="surface">
  <p class="eyebrow">Approach</p>
  <h3>Compare code in two ways</h3>
  <p>Normalize tokens, then compare syntax-tree structure. Combine those signals
  with a transparent 40/60 token-to-structure weighting.</p>
</div>
            """,
            unsafe_allow_html=True,
        )
    with output_col:
        st.markdown(
            """
<div class="surface">
  <p class="eyebrow">Output</p>
  <h3>Support careful review</h3>
  <p>Rank pairs, inspect side-by-side diffs, and export a CSV. A score is a
  prompt for human review, not proof of copying.</p>
</div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("#### Scope and limitations")
    st.markdown(
        "The detector handles Python source. Short or conventional programs can "
        "naturally resemble one another; no benchmark or measured accuracy result "
        "is available in this repository."
    )
    st.markdown("#### Run the detector as a separate app")
    st.code("streamlit run streamlit_app.py", language="bash")
    st.caption("Portfolio code: portfolio_app.py. Detector UI: streamlit_app.py.")

elif nav == "About":
    st.markdown('<p class="eyebrow">About</p>', unsafe_allow_html=True)
    st.markdown("## Your Name")
    st.markdown(
        "Add a short introduction here: the questions you like exploring, the "
        "data-science methods you use, and the kinds of problems you want to solve."
    )
    st.caption(
        "Your name, biography, education, work history, and skills are intentionally "
        "not invented. Replace this editable copy with verified details."
    )
    st.markdown("### Skills evidenced by this project")
    st.markdown(
        '<span class="tag">Python</span><span class="tag">Streamlit</span>'
        '<span class="tag">AST analysis</span><span class="tag">Token comparison</span>',
        unsafe_allow_html=True,
    )

else:
    st.markdown('<p class="eyebrow">Contact</p>', unsafe_allow_html=True)
    st.markdown("## Let’s talk about data.")
    st.markdown(
        "Add your preferred email and professional profile links to make this "
        "page ready for visitors."
    )
    st.markdown(
        "**Email:** [you@example.com](mailto:you@example.com) *(editable placeholder)*"
    )
    st.markdown(
        "**GitHub:** [jayeshdangi/minor-project]"
        "(https://github.com/jayeshdangi/minor-project)"
    )
