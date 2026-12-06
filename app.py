import streamlit as st
from pathlib import Path
from src.ingest import extract_documents
from src.rag import build_index, answer_question

st.set_page_config(page_title="SearchYourDocs | Enterprise Knowledge Assistant",
                   page_icon="📚", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1250px;}
.hero {padding: 1.4rem 1.6rem; border-radius: 16px;
background: linear-gradient(120deg,#14213d,#263f68); color:white; margin-bottom:1rem;}
.hero h1 {color:white; margin:0;}
.hero p {color:#dbeafe; margin:.4rem 0 0;}
.small-muted {color:#64748b; font-size:.9rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>📚 SearchYourDocs</h1><p>Ask questions across your documents. Get grounded answers with source references.</p></div>', unsafe_allow_html=True)
st.warning("Portfolio prototype only. Do not upload confidential, personal, regulated, or sensitive company documents. This demo does not provide access control or enterprise-grade data isolation.")

with st.sidebar:
    st.header("Workspace")
    st.caption("Upload documents to create a temporary knowledge base.")
    uploaded = st.file_uploader("Add documents", type=["pdf","docx","txt","md"], accept_multiple_files=True)
    api_key = st.text_input("OpenAI API key (optional)", type="password",
                            help="Without a key, the app returns retrieved excerpts rather than generated answers.")
    top_k = st.slider("Retrieved passages", 2, 8, 4)
    st.divider()
    st.caption("Supported: PDF, DOCX, TXT, Markdown")
    st.caption("Index and chat history are session-only.")

if "documents" not in st.session_state:
    st.session_state.documents = []
if "chunks" not in st.session_state:
    st.session_state.chunks = []
if "index" not in st.session_state:
    st.session_state.index = None
if "messages" not in st.session_state:
    st.session_state.messages = []

left, right = st.columns([1.3, 1])
with left:
    st.subheader("Your knowledge base")
    if st.button("Process uploaded documents", type="primary", disabled=not uploaded):
        with st.spinner("Extracting and indexing documents..."):
            docs = extract_documents(uploaded)
            chunks, index = build_index(docs)
            st.session_state.documents = docs
            st.session_state.chunks = chunks
            st.session_state.index = index
            st.session_state.messages = []
        st.success(f"Indexed {len(docs)} document(s) into {len(chunks)} searchable passages.")
    if st.session_state.documents:
        for doc in st.session_state.documents:
            st.write(f"📄 **{doc['name']}**")
            st.caption(f"{len(doc['text']):,} extracted characters")
    else:
        st.info("Upload documents in the sidebar, then select **Process uploaded documents**.")
with right:
    st.subheader("Index overview")
    m1, m2 = st.columns(2)
    m1.metric("Documents", len(st.session_state.documents))
    m2.metric("Passages", len(st.session_state.chunks))
    st.caption("Retrieval uses local TF-IDF vectors in this starter edition.")

st.divider()
st.subheader("Chat with your documents")
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Sources"):
                for s in msg["sources"]:
                    st.caption(f"{s['source']} · {s['location']} · relevance {s['score']:.3f}")
                    st.write(s["excerpt"])

question = st.chat_input("Ask something about your uploaded documents...")
if question:
    if not st.session_state.chunks or st.session_state.index is None:
        st.error("Please upload and process at least one document first.")
    else:
        st.session_state.messages.append({"role":"user","content":question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Searching your documents..."):
                result = answer_question(question, st.session_state.chunks,
                                         st.session_state.index, api_key or None, top_k)
            st.markdown(result["answer"])
            if result["sources"]:
                with st.expander("Sources and retrieved passages", expanded=True):
                    for s in result["sources"]:
                        st.markdown(f"**{s['source']}** · {s['location']} · score `{s['score']:.3f}`")
                        st.write(s["excerpt"])
            st.session_state.messages.append({
                "role":"assistant","content":result["answer"],"sources":result["sources"]
            })

if st.session_state.messages:
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()
