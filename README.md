# Data Scientist Portfolio and Code Plagiarism Detector

The portfolio and detector are separate Streamlit apps. The portfolio showcases
the detector as a case study; the detector remains independently runnable.

## Run locally

```bash
python -m pip install -r requirement.txt
streamlit run portfolio_app.py
```

Run the detector app separately:

```bash
streamlit run streamlit_app.py
```

## Personalize the portfolio

The app intentionally uses editable placeholders for your name, biography, and
email. Update the copy in `portfolio_app.py` with details you can verify before
publishing. The GitHub link currently points to this repository.

## Featured project

The detector compares Python code using normalized token shingles and AST
structure features. It ranks pairs, displays side-by-side diffs, and exports
comparison results as CSV. Similarity scores are prompts for human review, not
proof of copying. Short or conventional programs can naturally look alike.

The portfolio UI is in `portfolio_app.py`; the detector UI is in
`streamlit_app.py`; and the comparison logic is in `plagiarism_detector.py`.

Run the focused checks with:

```bash
python -m unittest
```
