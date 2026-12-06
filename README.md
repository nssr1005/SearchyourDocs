# SearchYourDocs — Enterprise Document Intelligence

A portfolio starter for a retrieval-augmented generation (RAG) application that lets users upload PDF, DOCX, TXT and Markdown documents, retrieve relevant passages, and optionally generate grounded answers with an LLM.

## Features

- Multi-file document upload
- PDF page-aware extraction; DOCX and text extraction
- Overlapping word-based chunking
- TF-IDF retrieval with cosine similarity
- Optional OpenAI answer synthesis with source context
- Source filename and page/location references
- Retrieved passage inspection
- Session-only document index and chat history
- Clear warning for sensitive documents

## Architecture

1. **Ingestion:** `src/ingest.py` extracts text and preserves PDF page labels.
2. **Chunking:** `src/rag.py` splits content into overlapping passages.
3. **Indexing:** TF-IDF creates sparse vectors for each passage.
4. **Retrieval:** cosine similarity ranks passages for a user question.
5. **Generation (optional):** OpenAI receives the question and retrieved excerpts, with instructions to stay grounded in the excerpts.
6. **UI:** `app.py` provides upload, indexing, chat, and source inspection.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run on Replit

Import this repository into Replit. The `.replit` run command launches Streamlit on port 5000. Add `OPENAI_API_KEY` as a Replit Secret if you want LLM-generated answers. The UI also accepts a temporary key for a quick demo; avoid this on shared machines.

## Evaluation plan

Do not claim performance without running a benchmark. Build a test set of questions with expected source passages, then measure:

- **Recall@K:** proportion of relevant evidence retrieved in the top K passages.
- **Precision@K:** proportion of top K passages judged relevant.
- **MRR:** rank of the first relevant passage.
- **Citation accuracy:** whether cited source/page actually supports the claim.
- **Faithfulness:** whether answer claims are supported by retrieved evidence.
- **Latency:** retrieval and generation response time.

## Current limitations

This is an intermediate starter, not a production enterprise search system:

- TF-IDF is lexical retrieval, not semantic embeddings.
- No FAISS/vector database in this version.
- No authentication, tenant isolation, RBAC, or document-level permissions.
- Uploaded content and chat are held in Streamlit session memory and are not durable.
- PDF extraction quality depends on text being embedded; OCR for scanned PDFs is not included.
- LLM answers can still be incorrect; citations must be checked.
- Do not upload confidential, personal, regulated, or sensitive documents.

## Planned upgrades

1. Sentence-transformer embeddings and FAISS semantic search.
2. Hybrid retrieval (BM25 + vector search) and reranking.
3. OCR for scanned PDFs.
4. Persistent document metadata and chat history.
5. Authentication, tenant isolation, and document-level authorization.
6. Automated retrieval and answer-quality evaluation.
7. Streaming responses and observability.

## Dataset / demo documents

Use public, non-sensitive documents you have permission to process. Do not commit private company documents or API keys to GitHub.
