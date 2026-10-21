import asyncio

import streamlit as st

from src.retrieval.service import ask
from src.retrieval.session_corpus import answer as answer_documents

st.set_page_config(page_title="Enterprise Knowledge GraphRAG", page_icon="🔎", layout="wide")
st.title("Enterprise Knowledge Intelligence GraphRAG")
st.caption("Traceable answers over CUAD contracts, official public-source snapshots, and your own enterprise documents")

with st.sidebar:
    st.header("About this workspace")
    st.write("Demo mode searches CUAD locally. Production mode combines pgvector, Neo4j and configurable OpenAI-compatible providers.")
    top_k = st.slider("Evidence chunks", 3, 10, 6)
    st.info("Evidence discovery only—not legal, medical, financial or investment advice.")

contracts_tab, upload_tab, sources_tab = st.tabs(["CUAD contract search", "Ask your documents", "Enterprise sources"])

with contracts_tab:
    examples = ["Which agreements mention governing law?", "What obligations relate to payment?", "Which contracts discuss termination?"]
    example = st.selectbox("Example contract questions", [""] + examples)
    question = st.text_input("Ask a contract question", value=example, placeholder="Ask about parties, dates, law, obligations, restrictions or assets")
    if st.button("Search contracts", type="primary", use_container_width=True) and question.strip():
        with st.spinner("Retrieving evidence..."):
            result = asyncio.run(ask(question))
        st.subheader("Grounded answer")
        st.write(result.answer)
        st.caption(f"Retrieval mode: {result.mode}")
        for index, contract_item in enumerate(result.evidence[:top_k], start=1):
            with st.expander(f"{index}. {contract_item.title} · score {contract_item.score:.2f}"):
                st.code(contract_item.chunk_id, language=None)
                st.write(" > ".join(contract_item.section_path))
                st.write(contract_item.text)

with upload_tab:
    st.subheader("Private session knowledge workspace")
    uploads = st.file_uploader("Upload enterprise documents", type=["txt", "md", "csv", "json"], accept_multiple_files=True)
    documents = [(item.name, item.getvalue().decode("utf-8", errors="replace")) for item in uploads]
    st.caption(f"{len(documents)} documents loaded in this session. Files are not written by this demo.")
    own_question = st.text_input("Ask your enterprise knowledge", placeholder="Example: What approval is required before assignment?")
    if st.button("Search my documents", use_container_width=True) and own_question.strip():
        response, evidence = answer_documents(own_question, documents, top_k)
        st.subheader("Grounded answer")
        st.write(response)
        if not evidence:
            st.warning("Insufficient indexed evidence. The system did not guess.")
        for index, upload_item in enumerate(evidence, start=1):
            with st.expander(f"{index}. {upload_item.title} · similarity {upload_item.score:.2f}"):
                st.code(upload_item.chunk_id, language=None)
                st.write(upload_item.text)

with sources_tab:
    st.subheader("Expandable enterprise knowledge layer")
    st.markdown("- **CUAD:** commercial-contract clauses and evidence\n- **SEC EDGAR:** public-company filing facts and metadata\n- **World Bank:** economic and country indicators\n- **Your documents:** policies, reports, contracts, JSON and CSV extracts")
    st.info("Official-source connectors create explicit snapshots. As-of dates and source URLs should travel with every indexed record.")
