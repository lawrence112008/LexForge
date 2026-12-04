# LexForge — Cross-Jurisdictional Regulatory Conflict Resolver

A student competition prototype that compares **user-provided** regulatory text, flags possible opposing requirements, displays verbatim excerpts, and drafts a cautious technical architecture checklist.

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run:

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Start the app:

```bash
streamlit run app.py
```

## Deploy with GitHub + Streamlit Community Cloud

1. Create a GitHub repository named `lexforge`.
2. Upload `app.py`, `lexforge.py`, `requirements.txt`, and `README.md`.
3. Sign in to Streamlit Community Cloud with GitHub.
4. Create an app, select the repository, branch `main`, and main file `app.py`.
5. Deploy.

## Important limitations

- The prototype does not connect to a legal database or verify whether laws are current.
- Users must paste/upload the exact legal text and supply the source details.
- Conflict detection is conservative keyword-pattern matching, not legal reasoning.
- Every flagged pair is a review lead, not a legal conclusion.
- The architecture suggestions are generic engineering controls and must be tailored by qualified counsel and security professionals.
- It must never be used to remove mandatory rights or statutory notification deadlines.

## Suggested competition demo

Use two clearly labelled **fictional training excerpts** to demonstrate the interface. Do not present fictional text as actual law. Then show the verbatim evidence, potential conflict matrix, architecture checklist, and exported report.
