import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import datetime
from lexforge import analyze_documents, build_report

st.set_page_config(page_title="LexForge | Regulatory Conflict Resolver", page_icon="⚖️", layout="wide")

st.title("⚖️ LexForge")
st.subheader("Cross-Jurisdictional Regulatory Conflict Resolver")
st.caption("A compliance-engineering prototype for comparing user-provided regulatory text.")

st.warning(
    "Important: LexForge produces preliminary compliance-engineering drafts, not legal advice. "
    "It does not determine whether a law applies or resolve legal conflicts conclusively. "
    "Have qualified counsel review every result."
)

with st.sidebar:
    st.header("How to use")
    st.markdown(
        "1. Add regulatory text from each jurisdiction.\n"
        "2. Enter the exact source title and official URL.\n"
        "3. Click **Analyze regulations**.\n"
        "4. Review the verbatim evidence and uncertainty notes.\n"
        "5. Download the draft report."
    )
    st.info("For the safest demo, use official legal text that you have independently retrieved.")

st.markdown("### 1. Add regulatory documents")
st.write("Paste text or upload plain-text files. Each document should represent one jurisdiction or regulatory source.")

if "docs" not in st.session_state:
    st.session_state.docs = [
        {"jurisdiction": "Jurisdiction A", "title": "", "url": "", "text": ""},
        {"jurisdiction": "Jurisdiction B", "title": "", "url": "", "text": ""},
    ]

for i, doc in enumerate(st.session_state.docs):
    with st.expander(f"Regulatory source {i+1}: {doc['jurisdiction']}", expanded=(i < 2)):
        doc["jurisdiction"] = st.text_input("Jurisdiction / regulator", value=doc["jurisdiction"], key=f"j_{i}")
        doc["title"] = st.text_input("Exact law / regulation / section title", value=doc["title"], key=f"t_{i}")
        doc["url"] = st.text_input("Official source URL (optional, but recommended)", value=doc["url"], key=f"u_{i}")
        uploaded = st.file_uploader("Upload .txt or .md file", type=["txt", "md"], key=f"f_{i}")
        if uploaded:
            try:
                doc["text"] = uploaded.getvalue().decode("utf-8")
                st.success(f"Loaded {uploaded.name}")
            except UnicodeDecodeError:
                st.error("Please save the file as UTF-8 text and upload again.")
        doc["text"] = st.text_area("Or paste the exact regulatory text here", value=doc["text"], height=180, key=f"x_{i}")

c1, c2 = st.columns(2)
with c1:
    if st.button("＋ Add another source"):
        st.session_state.docs.append({"jurisdiction": f"Jurisdiction {len(st.session_state.docs)+1}", "title": "", "url": "", "text": ""})
        st.rerun()
with c2:
    if st.button("Clear all sources"):
        st.session_state.docs = []
        st.rerun()

st.markdown("### 2. Optional product feature")
feature = st.text_area(
    "Describe the proposed product feature",
    placeholder="Example: A global customer-support platform stores customer records in regional databases and allows support staff in another country to access selected records.",
    height=100,
)

st.markdown("### 3. Simulated amendment (optional)")
amendment = st.text_area(
    "Paste proposed amendment text to test its potential impact",
    placeholder="Paste the exact proposed amendment text here. Label it as a simulation, not enacted law.",
    height=100,
)

if st.button("🔎 Analyze regulations", type="primary", use_container_width=True):
    valid_docs = [d for d in st.session_state.docs if d["text"].strip()]
    if len(valid_docs) < 2:
        st.error("Please provide at least two regulatory texts so LexForge can compare them.")
    else:
        with st.spinner("Comparing supplied text and extracting evidence..."):
            result = analyze_documents(valid_docs, feature, amendment)
            st.session_state.result = result
            st.session_state.report = build_report(result, feature, amendment)
        st.success("Analysis complete. Treat every flagged item as a review lead, not a legal conclusion.")

if "result" in st.session_state:
    result = st.session_state.result
    st.markdown("---")
    st.header("Analysis results")
    m1, m2, m3 = st.columns(3)
    m1.metric("Sources analyzed", len(result["sources"]))
    m2.metric("Potential conflict pairs", len(result["conflicts"]))
    m3.metric("Unverified legal conclusions", "All")

    st.subheader("Potential conflict matrix")
    if result["conflicts"]:
        df = pd.DataFrame(result["conflicts"])
        st.dataframe(df, use_container_width=True, hide_index=True)
        for n, item in enumerate(result["conflicts"], 1):
            with st.expander(f"Evidence {n}: {item['topic']} — {item['status']}"):
                st.markdown(f"**Source A:** {item['source_a']}")
                st.code(item["quote_a"], language=None)
                st.markdown(f"**Source B:** {item['source_b']}")
                st.code(item["quote_b"], language=None)
                st.markdown(f"**Why flagged:** {item['reason']}")
                st.markdown("**Review note:** This is a text-pattern signal only. Check definitions, scope, exceptions, effective dates, hierarchy and legal interpretation.")
    else:
        st.info("No potential conflict pattern was detected. This does not prove the documents are compatible.")

    st.subheader("Source traceability")
    for src in result["sources"]:
        st.markdown(f"- **{src['jurisdiction']} — {src['title'] or 'Untitled source'}**")
        st.write(f"Official URL supplied: {src['url'] or 'Not supplied'}")
        st.write(f"Text segments reviewed: {src['segment_count']}")

    st.subheader("Technical architecture draft")
    for item in result["architecture"]:
        st.markdown(f"- {item}")
    st.subheader("Simulated amendment impact")
    st.write(result["amendment_note"])

    st.download_button(
        "⬇️ Download compliance draft (Markdown)",
        data=st.session_state.report.encode("utf-8"),
        file_name="lexforge_compliance_draft.md",
        mime="text/markdown",
        use_container_width=True,
    )
    csv_data = pd.DataFrame(result["conflicts"]).to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download conflict matrix (CSV)",
        data=csv_data,
        file_name="lexforge_conflict_matrix.csv",
        mime="text/csv",
        use_container_width=True,
    )

st.markdown("---")
st.caption("Prototype note: no external legal database is queried. LexForge only analyzes text supplied by the user and preserves matched excerpts verbatim.")
