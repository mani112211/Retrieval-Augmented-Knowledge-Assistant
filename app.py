"""
PolicyPulse AI — Enterprise Policy Knowledge Hub.

Run:
    streamlit run app.py
"""

from __future__ import annotations

import time
import streamlit as st

from src import config, generator, retriever, vector_store

# ------------------------------------------------------------------ page config ---
st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------ custom css ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    h1, h2, h3, h4, .brand-header {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }

    /* Main Container Padding */
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 3rem;
        max-width: 1240px;
    }

    /* Hero Header Styling */
    .hero-container {
        background: linear-gradient(135deg, rgba(79, 70, 229, 0.16) 0%, rgba(147, 51, 234, 0.1) 50%, rgba(15, 23, 42, 0.6) 100%);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 20px;
        padding: 2rem 2.2rem;
        margin-bottom: 2rem;
        box-shadow: 0 12px 35px -10px rgba(79, 70, 229, 0.25);
        backdrop-filter: blur(12px);
    }

    .hero-title {
        font-size: 2.3rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        background: linear-gradient(90deg, #a5b4fc 0%, #e0e7ff 50%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }

    .hero-subtitle {
        color: #cbd5e1;
        font-size: 1.02rem;
        margin-bottom: 1.4rem;
        line-height: 1.6;
        max-width: 900px;
    }

    /* Status Badges */
    .badge-container {
        display: flex;
        flex-wrap: wrap;
        gap: 0.65rem;
        align-items: center;
    }

    .badge-pill {
        background: rgba(30, 41, 59, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.14);
        color: #e2e8f0;
        padding: 0.35rem 0.85rem;
        border-radius: 30px;
        font-size: 0.82rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15);
    }

    .badge-active {
        background: rgba(16, 185, 129, 0.18);
        border-color: rgba(16, 185, 129, 0.45);
        color: #34d399;
    }

    /* Sidebar Glassmorphism */
    [data-testid="stSidebar"] {
        background: #090d16;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Metric Cards */
    [data-testid="stMetricValue"] {
        font-family: 'Outfit', sans-serif;
        font-size: 1.9rem !important;
        font-weight: 800;
        color: #818cf8 !important;
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.85rem !important;
        color: #94a3b8 !important;
        font-weight: 500;
    }

    /* Visual Source Card */
    .source-card {
        background: #1e293b;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.75rem;
        transition: all 0.25s ease;
    }

    .source-card:hover {
        border-color: rgba(129, 140, 248, 0.5);
        box-shadow: 0 6px 24px rgba(79, 70, 229, 0.18);
    }

    .source-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .source-title {
        font-weight: 600;
        color: #f8fafc;
        font-size: 0.93rem;
    }

    .match-badge {
        background: linear-gradient(90deg, rgba(79, 70, 229, 0.25) 0%, rgba(147, 51, 234, 0.25) 100%);
        color: #c7d2fe;
        border: 1px solid rgba(129, 140, 248, 0.4);
        padding: 0.2rem 0.6rem;
        border-radius: 8px;
        font-size: 0.78rem;
        font-weight: 700;
    }

    /* Buttons & Touch points */
    .stButton>button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
    }

    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.25);
    }

    /* Chat Styling */
    [data-testid="stChatMessage"] {
        background: rgba(30, 41, 59, 0.5) !important;
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 16px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }

    .stChatInputContainer {
        border-radius: 16px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ state ---
if "messages" not in st.session_state:
    st.session_state.messages = []


def get_stats() -> dict:
    try:
        info = vector_store.stats()
        info.setdefault("backend", config.VECTOR_BACKEND)
        return info
    except Exception as exc:
        return {
            "chunks": 0,
            "sources": [],
            "backend": config.VECTOR_BACKEND,
            "error": str(exc),
        }


# ---------------------------------------------------------------- sidebar ---
with st.sidebar:
    st.markdown("### ⚡ PolicyPulse AI")
    st.caption("Corporate Knowledge & Compliance Hub")
    st.divider()

    stats = get_stats()

    st.markdown("#### 🔍 Knowledge Vault Status")
    st.caption(f"Storage Engine: **{stats.get('backend', config.VECTOR_BACKEND).upper()}**")

    if stats.get("error"):
        st.error(f"Vault Initialization Error: {stats['error']}")
    elif stats["chunks"] == 0:
        st.warning(
            "Knowledge vault is unindexed.\n\n"
            "Run this command to build index:\n\n"
            "```bash\npython -m src.ingest\n```"
        )
    else:
        col_a, col_b = st.columns(2)
        col_a.metric("Total Chunks", stats["chunks"])
        col_b.metric("Active Policies", len(stats["sources"]))

        with st.expander("📁 Loaded Documents"):
            for source in stats["sources"]:
                st.markdown(f"• `{source}`")

    st.divider()

    st.markdown("#### 🎛️ Semantic Search Controls")
    top_k = st.slider(
        "Top-K Retrieval Chunks",
        min_value=1,
        max_value=8,
        value=config.TOP_K,
        help="Maximum relevant chunks extracted per query.",
    )
    threshold = st.slider(
        "Cosine Confidence Threshold",
        min_value=0.0,
        max_value=1.0,
        value=config.SIMILARITY_THRESHOLD,
        step=0.05,
        help="Minimum similarity score required to include a document chunk.",
    )

    st.divider()

    st.markdown("#### 📤 Import New Policies")
    uploaded = st.file_uploader(
        "Upload corporate files",
        type=["md", "txt", "pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    if uploaded and st.button("🚀 Process & Ingest Files", use_container_width=True):
        config.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        for file in uploaded:
            (config.UPLOADS_DIR / file.name).write_bytes(file.getvalue())

        with st.spinner("Extracting & embedding document vectors..."):
            from src.ingest import ingest

            ingest(keep_existing=False)
        st.success(f"Successfully processed {len(uploaded)} policy file(s)!")
        st.rerun()

    st.divider()
    if st.button("🗑️ Reset Session", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ------------------------------------------------------------------- main header ---
st.markdown(
    f"""
    <div class="hero-container">
        <div class="hero-title">PolicyPulse AI — Corporate Intelligence</div>
        <div class="hero-subtitle">
            Autonomous Enterprise Policy Engine — delivers verified answers directly backed by official corporate documents with strict source auditing and zero hallucination.
        </div>
        <div class="badge-container">
            <span class="badge-pill badge-active">🟢 Verified Knowledge Engine</span>
            <span class="badge-pill">🛡️ Zero-Hallucination Active</span>
            <span class="badge-pill">⚡ Engine: {config.CHAT_MODEL}</span>
            <span class="badge-pill">🗄️ Backend: {stats.get('backend', config.VECTOR_BACKEND).upper()}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not config.get_api_key():
    st.error(
        "**GOOGLE_API_KEY Missing**\n\n"
        "- Local: Set key in `.env` file.\n"
        "- Cloud Deployment: Set key in **Settings → Secrets**.\n\n"
        "Obtain key from Google AI Studio: https://aistudio.google.com/apikey"
    )
    st.stop()

# ---------------------------------------------------------------- sample prompts ---
if not st.session_state.messages and stats.get("chunks", 0) > 0:
    st.markdown("#### 💡 Quick Inquiry Samples")
    st.caption("Click any query card below to immediately query the policy engine:")

    cols = st.columns(3)
    samples = [
        ("🏖️ Vacation & Leave Policy", "Annual leave policy limits and carry-forward guidelines kya hain?"),
        ("🏡 Hybrid & Remote Work", "Remote working eligibility and mandatory core hours kya hain?"),
        ("💳 Expense Approvals", "PKR 40,000 travel expense reimbursement kis se approve karwani paregi?"),
    ]

    for col, (label, question_text) in zip(cols, samples):
        with col:
            st.markdown(f"**{label}**")
            if st.button(question_text, key=label, use_container_width=True):
                st.session_state.pending = question_text
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)


# ---------------------------------------------------------------- source renderer ---
def render_sources(answer: generator.Answer) -> None:
    """Renders visual verification cards for cited document sources."""
    hits = answer.sources
    if not hits:
        return

    with st.expander(f"📑 Verified Citations & References ({len(hits)})", expanded=False):
        for i, hit in enumerate(hits, start=1):
            score_pct = int(hit.score * 100)
            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-header">
                        <span class="source-title">📄 {i}. <code>{hit.source}</code> (Chunk #{hit.chunk_index})</span>
                        <span class="match-badge">🎯 {score_pct}% Match ({hit.score:.3f})</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.code(hit.text, language="markdown")
            if i < len(hits):
                st.divider()


# ---------------------------------------------------------------- render chat history ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("is_fallback"):
            st.warning(message["content"])
        else:
            st.markdown(message["content"])

        if message.get("answer") is not None:
            render_sources(message["answer"])
            meta = message.get("meta")
            if meta:
                st.caption(meta)


# ---------------------------------------------------------------- chat input & response ---
question = st.chat_input("Ask any query regarding enterprise policies, benefits, or compliance...")
if "pending" in st.session_state:
    question = st.session_state.pop("pending")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching corporate policy vault..."):
            started = time.perf_counter()
            try:
                result = retriever.retrieve(question, top_k=top_k, threshold=threshold)
                answer = generator.generate(result, available_topics=stats["sources"])
            except Exception as exc:
                st.error(f"Query Processing Error: {exc}")
                st.stop()
            elapsed = time.perf_counter() - started

        if answer.is_fallback:
            st.warning(answer.text)
        else:
            st.markdown(answer.text)

        render_sources(answer)

        meta = (
            f"⏱️ **{elapsed:.2f}s query latency** · "
            f"**{len(answer.sources)}/{len(result.all_hits)}** chunks above threshold (`{threshold:.2f}`) · "
            f"Best match confidence: **{result.best_score:.3f}** · Model: `{config.CHAT_MODEL}`"
        )
        st.caption(meta)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer.text,
            "is_fallback": answer.is_fallback,
            "answer": answer,
            "meta": meta,
        }
    )
