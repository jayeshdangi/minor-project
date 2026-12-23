# Data Scientist Portfolio

A responsive Streamlit portfolio featuring the repository's Code Plagiarism
Detector as an interactive project demo.

## Run locally

```bash
python -m pip install -r requirement.txt
streamlit run streamlit_app.py
```

## Personalize the portfolio

The app intentionally uses editable placeholders for your name, biography, and
email. Update the copy in `streamlit_app.py` with details you can verify before
publishing. The GitHub link currently points to this repository.

## Featured project

The detector compares Python code using normalized token shingles and AST
structure features. It ranks pairs, displays side-by-side diffs, and exports
comparison results as CSV. Similarity scores are prompts for human review, not
proof of copying. Short or conventional programs can naturally look alike.

Run the focused checks with:

```bash
python -m unittest
```
