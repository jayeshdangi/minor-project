"""Code Plagiarism Detector - Streamlit application."""

import ast
import difflib
import html
from itertools import combinations
from pathlib import Path

import pandas as pd
import streamlit as st

from plagiarism_detector import compare_two

BASE = Path(__file__).parent / "sample_submissions"

st.set_page_config(page_title="Code Plagiarism Detector", page_icon="🔍", layout="wide")

st.title("🔍 Code Plagiarism Detector")
st.caption("Finds copied Python solutions in coding contests, even after variables are renamed.")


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
        "<style>table.diff{font-family:monospace;font-size:13px;width:100%}"
        ".diff_add{background:#d4f8d4}.diff_chg{background:#fff3b0}"
        ".diff_sub{background:#f8d4d4}</style>"
        + table
    )


def show_html(page: str) -> None:
    if hasattr(st, "iframe"):
        st.iframe(page, height=450)
    else:
        st.components.v1.html(page, height=450, scrolling=True)


tab_many, tab_two, tab_method = st.tabs(
    ["📂 Compare many files", "✍️ Compare two codes", "📘 How it works"]
)

with tab_many:
    source = st.radio(
        "Where are the submissions?",
        ["Upload my .py files", "Use sample files"],
        horizontal=True,
    )

    submissions: dict[str, str] = {}
    if source == "Upload my .py files":
        files = st.file_uploader(
            "Upload all submissions for ONE problem (at least 2 files)",
            type=["py"],
            accept_multiple_files=True,
        )
        for file in files or []:
            submissions[file.name] = file.getvalue().decode("utf-8", errors="replace")
    else:
        problems = (
            sorted(path.name for path in BASE.iterdir() if path.is_dir())
            if BASE.exists()
            else []
        )
        if not problems:
            st.warning("No sample folder found next to streamlit_app.py.")
        else:
            problem = st.selectbox("Sample problem", problems)
            for file in sorted((BASE / problem).glob("*.py")):
                submissions[file.name] = file.read_text(
                    encoding="utf-8", errors="replace"
                )

    min_score = st.slider("Show pairs with final score of at least (%)", 0, 100, 0, 5)

    if len(submissions) < 2:
        st.info("Add at least two .py files (all solutions to the SAME problem) to start.")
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

        col_files, col_pairs, col_high, col_review = st.columns(4)
        col_files.metric("Files", len(submissions))
        col_pairs.metric("Pairs compared", len(results))
        col_high.metric(
            "HIGH risk pairs", int(results["Verdict"].str.startswith("HIGH").sum())
        )
        col_review.metric(
            "Need review", int(results["Verdict"].str.startswith("MEDIUM").sum())
        )

        shown = results[results["Final score %"] >= min_score].reset_index(drop=True)
        st.subheader("Ranked pairs (most similar first)")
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
                ),
            },
        )
        st.caption("A high score means a human should review the pair, not proof of copying.")
        st.download_button(
            "⬇️ Download results as CSV",
            results.to_csv(index=False).encode("utf-8"),
            file_name="plagiarism_results.csv",
            mime="text/csv",
        )

        if not shown.empty:
            st.subheader("Side-by-side comparison")
            labels = [
                f"{row['File A']} vs {row['File B']} ({row['Final score %']}%)"
                for _, row in shown.iterrows()
            ]
            selected = st.selectbox("Pick a pair to inspect", labels)
            row = shown.iloc[labels.index(selected)]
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
    st.write("Paste two Python programs and click **Compare**.")
    default_a = (
        "def two_sum(nums, target):\n"
        "    seen = {}\n"
        "    for i, n in enumerate(nums):\n"
        "        if target - n in seen:\n"
        "            return [seen[target - n], i]\n"
        "        seen[n] = i\n"
    )
    default_b = (
        "def find_pair(arr, goal):\n"
        "    lookup = {}\n"
        "    for idx, val in enumerate(arr):\n"
        "        if goal - val in lookup:\n"
        "            return [lookup[goal - val], idx]\n"
        "        lookup[val] = idx\n"
    )
    left, right = st.columns(2)
    code_a = left.text_area("Code A", default_a, height=280)
    code_b = right.text_area("Code B", default_b, height=280)

    if st.button("Compare", type="primary"):
        invalid = []
        for label, code in (("A", code_a), ("B", code_b)):
            try:
                ast.parse(code)
            except SyntaxError:
                invalid.append(label)
        if invalid:
            st.warning(
                f"Code {', '.join(invalid)} has a syntax error, so its structure score is 0."
            )
        result = compare_two(code_a, code_b)
        metric_token, metric_ast, metric_final = st.columns(3)
        metric_token.metric("Token match", f"{result['token'] * 100:.1f}%")
        metric_ast.metric("Structure match", f"{result['ast'] * 100:.1f}%")
        metric_final.metric("Final score", f"{result['final'] * 100:.1f}%")
        show_verdict(result["verdict"])

with tab_method:
    st.markdown(
        """
### How it works

1. **Token match** removes comments and formatting, normalizes identifiers, and
   compares groups of up to four tokens.
2. **Structure match** uses Python's `ast` module to compare syntax-node and
   parent/child patterns without variable names or literal values.

The final score is `0.4 × token match + 0.6 × structure match`.

| Final score | Signal |
|---|---|
| 70% or more | HIGH - review manually |
| 50% to below 70% | MEDIUM - review manually |
| below 50% | LOW |

### Limits

- Python source only.
- Short or conventional programs can naturally look alike.
- Scores are review signals, not proof of misconduct.
        """
    )
