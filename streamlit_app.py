"""Data science portfolio and interactive code-similarity project demo."""

import ast
import difflib
import html
from itertools import combinations

import pandas as pd
import streamlit as st

from plagiarism_detector import compare_two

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
    [data-testid="stMetric"] {
        background: var(--panel);
        border: 1px solid var(--line);
        padding: 1rem;
        border-radius: 14px;
    }
    [data-testid="stMetricValue"] { color: var(--accent); }
    [data-testid="stTabs"] button { color: var(--muted); }
    [data-testid="stTabs"] button[aria-selected="true"] { color: var(--accent); }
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


def show_verdict(text: str) -> None:
    if text.startswith("HIGH"):
        st.error(text)
    elif text.startswith("MEDIUM"):
        st.warning(text)
    else:
        st.success(text)


def diff_page(name_a: str, code_a: str, name_b: str, code_b: str) -> str:
    table = difflib.HtmlDiff(wrapcolumn=70).make_table(
        code_a.splitlines(),
        code_b.splitlines(),
        html.escape(name_a),
        html.escape(name_b),
    )
    return (
        "<style>body{background:#fff;color:#111}table.diff{font-family:monospace;"
        "font-size:13px;width:100%}.diff_add{background:#d4f8d4}"
        ".diff_chg{background:#fff3b0}.diff_sub{background:#f8d4d4}</style>"
        + table
    )


def show_html(page: str) -> None:
    if hasattr(st, "iframe"):
        st.iframe(page, height=450)
    else:
        st.components.v1.html(page, height=450, scrolling=True)


def render_detector() -> None:
    st.markdown(
        '<p class="eyebrow">Interactive project demo</p>', unsafe_allow_html=True
    )
    st.markdown(
        "## Code Plagiarism Detector\n\n"
        "Compare Python submissions using normalized token patterns and syntax-tree "
        "structure. Scores are review signals, not proof of misconduct."
    )
    st.caption("Use only code you have permission to analyze.")
    tab_many, tab_two, tab_method = st.tabs(
        ["Compare multiple files", "Compare two snippets", "Method and limits"]
    )

    sample_code = {
        "solution_a.py": (
            "def two_sum(nums, target):\n"
            "    seen = {}\n"
            "    for i, value in enumerate(nums):\n"
            "        if target - value in seen:\n"
            "            return [seen[target - value], i]\n"
            "        seen[value] = i\n"
        ),
        "solution_b.py": (
            "def find_pair(items, goal):\n"
            "    lookup = {}\n"
            "    for position, number in enumerate(items):\n"
            "        if goal - number in lookup:\n"
            "            return [lookup[goal - number], position]\n"
            "        lookup[number] = position\n"
        ),
        "solution_c.py": (
            "def contains_duplicate(values):\n"
            "    return len(values) != len(set(values))\n"
        ),
    }

    with tab_many:
        source = st.radio(
            "Choose input",
            ["Try illustrative examples", "Upload Python files"],
            horizontal=True,
            key="many_source",
        )
        submissions: dict[str, str] = {}
        if source == "Try illustrative examples":
            submissions = sample_code
            st.caption("Illustrative toy examples; not benchmark or portfolio results.")
        else:
            files = st.file_uploader(
                "Upload at least two .py files for the same problem",
                type=["py"],
                accept_multiple_files=True,
                key="submission_files",
            )
            for file in files or []:
                submissions[file.name] = file.getvalue().decode(
                    "utf-8", errors="replace"
                )

        min_score = st.slider(
            "Minimum final score to show (%)", 0, 100, 0, 5, key="minimum_score"
        )
        if len(submissions) < 2:
            st.info("Add at least two Python files to compare.")
        else:
            rows = []
            for (name_a, code_a), (name_b, code_b) in combinations(
                submissions.items(), 2
            ):
                result = compare_two(code_a, code_b)
                rows.append(
                    {
                        "File A": name_a,
                        "File B": name_b,
                        "Token match %": round(result["token"] * 100, 1),
                        "Structure match %": round(result["ast"] * 100, 1),
                        "Final score %": round(result["final"] * 100, 1),
                        "Verdict": result["verdict"],
                    }
                )
            results = pd.DataFrame(rows).sort_values(
                "Final score %", ascending=False
            ).reset_index(drop=True)
            high_risk = int(results["Verdict"].str.startswith("HIGH").sum())
            review = int(results["Verdict"].str.startswith("MEDIUM").sum())

            col_files, col_pairs, col_high, col_review = st.columns(4)
            col_files.metric("Files", len(submissions))
            col_pairs.metric("Pairs compared", len(results))
            col_high.metric("High-risk signals", high_risk)
            col_review.metric("Review signals", review)

            shown = results[results["Final score %"] >= min_score].reset_index(
                drop=True
            )
            st.subheader("Ranked comparison pairs")
            st.dataframe(
                shown,
                hide_index=True,
                width="stretch",
                column_config={
                    "Final score %": st.column_config.ProgressColumn(
                        "Final score %",
                        min_value=0,
                        max_value=100,
                        format="%.1f%%",
                    )
                },
            )
            st.download_button(
                "Download results as CSV",
                results.to_csv(index=False).encode("utf-8"),
                file_name="plagiarism_results.csv",
                mime="text/csv",
            )
            if not shown.empty:
                labels = [
                    f"{row['File A']} vs {row['File B']} ({row['Final score %']}%)"
                    for _, row in shown.iterrows()
                ]
                choice = st.selectbox("Inspect a pair", labels)
                row = shown.iloc[labels.index(choice)]
                show_verdict(row["Verdict"])
                show_html(
                    diff_page(
                        row["File A"],
                        submissions[row["File A"]],
                        row["File B"],
                        submissions[row["File B"]],
                    )
                )

    with tab_two:
        left, right = st.columns(2)
        code_a = left.text_area(
            "Python code A", sample_code["solution_a.py"], height=280
        )
        code_b = right.text_area(
            "Python code B", sample_code["solution_b.py"], height=280
        )
        if st.button("Compare code", type="primary"):
            invalid = []
            for label, code in (("A", code_a), ("B", code_b)):
                try:
                    ast.parse(code)
                except SyntaxError:
                    invalid.append(label)
            if invalid:
                st.warning(
                    f"Code {', '.join(invalid)} has a syntax error; its structure "
                    "score is zero."
                )
            result = compare_two(code_a, code_b)
            metric_token, metric_ast, metric_final = st.columns(3)
            metric_token.metric("Token match", f"{result['token'] * 100:.1f}%")
            metric_ast.metric("Structure match", f"{result['ast'] * 100:.1f}%")
            metric_final.metric("Final score", f"{result['final'] * 100:.1f}%")
            show_verdict(result["verdict"])
            show_html(diff_page("Code A", code_a, "Code B", code_b))

    with tab_method:
        st.markdown(
            """
**Two complementary signals**

1. **Token similarity:** comments and formatting are ignored, identifiers are
   normalized, and groups of up to four tokens are compared.
2. **Structure similarity:** Python's built-in AST is reduced to syntax-node and
   parent/child patterns, ignoring variable names and literal values.

The final score weights structure at 60% and token similarity at 40%. Scores at
70% or higher are flagged **HIGH**, from 50% to below 70% **MEDIUM**, and below
50% **LOW**. Invalid syntax has a structure score of zero.

**Limitations:** Python only; short or conventional solutions can look alike.
Always review the code and context yourself. This tool cannot determine intent
or establish misconduct.
            """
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
    st.markdown(
        "## Featured work", help="Project information is based on this repository."
    )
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
    stat_one, stat_two, stat_three = st.columns(3)
    stat_one.metric("Signals", "Token + structure")
    stat_two.metric("Language", "Python")
    stat_three.metric("Decision support", "Human-led")
    st.info("Choose **Featured project** above to explore the live demo and case study.")

elif nav == "Featured project":
    st.markdown("## Case study · Code Plagiarism Detector")
    st.markdown(
        "This repository contains a Streamlit interface for comparing Python "
        "solutions. The project makes similarity signals inspectable rather than "
        "presenting them as definitive judgments."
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
        "The current implementation handles Python source. Short or conventional "
        "programs can naturally resemble one another; no benchmark or measured "
        "accuracy result is available in this repository."
    )
    render_detector()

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
