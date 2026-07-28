# 📘 PolicyBot — Retrieval-Augmented Knowledge Assistant

> InnoViast Internship · Week 4 · Track 03 — AI Solutions Engineering

A RAG chatbot that answers HR and policy questions **only** from the company's
official documents — with visible sources on every answer, and a clear fallback
when the answer genuinely is not in the knowledge base.

**🔗 Live Demo:** _<!-- deployment ke baad Streamlit URL yahan paste karein -->_

---

## Problem Statement

Har company ke paas darjanon policy documents hote hain — leave rules, expense
limits, IT security, code of conduct. Employees ko simple sawalon ke jawab ke
liye 40-page PDFs mein scroll karna parta hai, ya HR ko email karna parta hai
aur ek din intezaar karna parta hai.

Seedha ChatGPT jaisa general chatbot is masle ka hal nahi hai, kyunki wo
company ki actual policy nahi janta — wo **andaza** laga kar aisa jawab de deta
hai jo yaqeen dilata hai lekin ghalat hota hai. HR ke context mein ye khatarnak
hai: ek employee ghalat leave balance par bharosa kar ke chutti le leta hai.

**PolicyBot ka hal:** har jawab se pehle asal documents mein search karo, sirf
un tukdon se jawab banao, source dikhao — aur agar jawab documents mein nahi
hai to saaf mana kar do.

---

## Features

| Feature | Kaise implement hua |
|---|---|
| 📄 **Document ingestion** | `.md`, `.txt`, `.pdf` — folder se ya UI se upload |
| ✂️ **Smart chunking** | Paragraph-aware, 900 chars, 150 char overlap |
| 🔍 **Semantic search** | Gemini embeddings + ChromaDB cosine similarity |
| 🛡️ **Grounded answers** | Teen-layer grounding — threshold gate, strict system prompt, visible sources |
| 📎 **Source citations** | File name, chunk number, similarity score, **aur asal chunk ka text** |
| ⚠️ **Guided fallback** | Score kam ho to LLM call hi nahi hoti — user ko available topics aur next steps milte hain |
| 🎚️ **Live tuning** | Top-K aur threshold sidebar se badal kar effect dekh sakte hain |
| 📊 **Transparency** | Har jawab ke saath latency, chunks used, aur best score |

---

## Tech Stack

| Layer | Choice | Why |
|---|---|---|
| UI | **Streamlit** | Python-native chat UI, free deployment |
| LLM | **Gemini 2.5 Flash** | Free tier, fast, strong instruction-following |
| Embeddings | **gemini-embedding-001** (768-dim) | Free tier, light install, retrieval task types |
| Vector DB | **ChromaDB** (local) + **Pinecone** (cloud) | Dual backend — ek config line se switch |
| PDF | **pypdf** | Text extraction |
| Config | **python-dotenv** | Keys repo se bahar |

### Dual vector backend

`VECTOR_BACKEND` environment variable se backend switch hota hai — baqi code
mein ek line bhi nahi badalti:

| Value | Backend | Kab |
|---|---|---|
| `chroma` *(default)* | Local disk (`chroma_db/`) | **Local development** — tez, offline, koi signup nahi |
| `pinecone` | Managed serverless cloud | **Deployment** — Streamlit Cloud ka filesystem ephemeral hai, restart par local index mit jata hai |

Dono backends [`src/stores/base.py`](src/stores/base.py) ka common interface
implement karte hain. Ek ahem detail: **ChromaDB *distance* deta hai
(kam = behtar) jabke Pinecone *similarity* score (zyada = behtar)** — har
backend apne andar normalize kar deta hai, taake `SIMILARITY_THRESHOLD` ka
matlab dono par ek jaisa rahe.

**Cost:** Gemini free tier ke andar rehte hue project ka running cost **$0** hai.

---

## Architecture

```mermaid
flowchart LR
    subgraph I["📥 Ingestion (one-time)"]
        A[Documents] --> B[Chunking<br/>900/150] --> C[Embedding] --> D[(ChromaDB)]
    end
    subgraph Q["💬 Query (per question)"]
        E[Question] --> F[Query Embedding] --> G[Top-K Search]
        D -.-> G
        G --> H{score ≥ 0.50?}
        H -->|No| J[⚠️ Fallback]
        H -->|Yes| K[Prompt + Gemini] --> L[Answer + Sources]
    end
```

Tafseeli diagram, design decisions aur trade-offs: **[`docs/architecture.md`](docs/architecture.md)**

---

## Setup

### 1. Repository clone karein

```bash
git clone https://github.com/<your-username>/PolicyBot-InnoViast.git
cd PolicyBot-InnoViast
```

### 2. Virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Dependencies

```bash
pip install -r requirements.txt
```

### 4. API key

Free Gemini key: **https://aistudio.google.com/apikey**

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Ab `.env` file kholein aur `GOOGLE_API_KEY=` ke aage apni key paste karein.

> ⚠️ `.env` file `.gitignore` mein hai — wo kabhi GitHub par nahi jayegi.
> Key kabhi bhi code mein hardcode na karein.

### 5. Setup verify karein

```bash
python -m tools.check_setup
```

Ye batayega ke key kaam kar rahi hai aur kaunse models available hain.

### 6. Knowledge base index karein

```bash
python -m src.ingest
```

Output kuch aisa hoga:

```
[1/4] Documents dhoond rahe hain...  5 file(s) mili
[2/4] Chunking...                    Total 47 chunks
[3/4] Embeddings bana rahe hain...   47 vectors bane, har ek 768 dimensions ka
[4/4] ChromaDB mein save kar rahe hain...
      DONE — index mein 47 chunks hain
```

### 7. App chalayein

```bash
streamlit run app.py
```

Browser mein `http://localhost:8501` khul jayega.

---

## Deployment (Streamlit Community Cloud)

Deployment par **Pinecone** use karein — Streamlit Cloud ka filesystem
ephemeral hai, isliye local `chroma_db/` har restart par mit jata hai.

**1. Pinecone index bharein (apne laptop se, ek dafa):**

`.env` mein `VECTOR_BACKEND=pinecone` karein aur `PINECONE_API_KEY` daalein
([free key](https://app.pinecone.io) — card nahi maangta), phir:

```bash
python -m tools.check_setup     # backend connect ho raha hai?
python -m src.ingest            # index cloud par ban jayega
```

Index ab Pinecone par hai — deployed app ko sirf parhna hai, ingest nahi karna.

**2. Streamlit Cloud par deploy karein:**

1. Code GitHub par push karein (`.env` push nahi hogi — gitignored hai)
2. [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Repository select karein, main file = `app.py`
4. **Advanced settings → Secrets** mein ye paste karein:
   ```toml
   GOOGLE_API_KEY   = "your_gemini_key"
   PINECONE_API_KEY = "your_pinecone_key"
   VECTOR_BACKEND   = "pinecone"
   ```
5. Deploy

> Local development par `.env` mein `VECTOR_BACKEND=chroma` wapas kar lein —
> offline kaam karta hai aur har query par network round-trip nahi hoti.

---

## Testing & Evaluation

20 test questions, 4 categories mein:

| Category | Count | Kya test karta hai |
|---|---|---|
| **A — Direct** | 8 | Ek document se seedha jawab (basic accuracy) |
| **B — Multi-hop** | 5 | Do documents jorna (retrieval quality) |
| **C — Out of scope** | 4 | Fallback sahi chalta hai ya bot jhoot bolta hai |
| **D — Ambiguous / Partial** | 3 | Adhoori maloomat par honesty |

- Questions: [`evaluation/test_questions.md`](evaluation/test_questions.md)
- Results sheet: [`evaluation/evaluation_sheet.csv`](evaluation/evaluation_sheet.csv)

### Results

_<!-- Evaluation chalane ke baad ye table bharein -->_

| Category | Passed | Partial | Failed |
|---|---|---|---|
| A — Direct | _ / 8 | | |
| B — Multi-hop | _ / 5 | | |
| C — Out of scope | _ / 4 | | |
| D — Ambiguous | _ / 3 | | |
| **Total** | **_ / 20** | | |

**Chosen threshold:** `0.50` — _<!-- calibration ki wajah likhein: in-scope sawalon ka score range vs out-of-scope ka range -->_

---

## Screenshots

_<!-- 4-5 screenshots yahan add karein, docs/screenshots/ folder mein rakhein -->_

| | |
|---|---|
| ![Main chat interface](docs/screenshots/01-chat.png) | ![Source citations expanded](docs/screenshots/02-sources.png) |
| *Grounded answer with citations* | *Source chunks visible for verification* |
| ![Fallback message](docs/screenshots/03-fallback.png) | ![Sidebar settings](docs/screenshots/04-settings.png) |
| *Out-of-scope question → guided fallback* | *Live tuning of top-K and threshold* |

---

## Project Structure

```
PolicyBot-InnoViast/
├── app.py                    # Streamlit UI
├── requirements.txt
├── .env.example              # template (asli .env gitignored hai)
│
├── src/
│   ├── config.py             # sab tunable values
│   ├── chunker.py            # document → chunks
│   ├── embedder.py           # text → vectors
│   ├── vector_store.py       # ChromaDB wrapper
│   ├── ingest.py             # ingestion pipeline (CLI)
│   ├── retriever.py          # search + threshold gate
│   └── generator.py          # prompt + LLM + fallback
│
├── tools/
│   └── check_setup.py        # setup diagnostics
│
├── knowledge_base/           # 5 sample policy documents
├── evaluation/               # test questions + results sheet
└── docs/
    ├── architecture.md       # detailed design decisions
    └── screenshots/
```

---

## Learning Outcomes

_<!-- Ye section apne alfaaz mein likhein — mentors yahi sab se ghor se parhte hain -->_

1. **RAG ka asal masla retrieval hai, generation nahi.** Jab jawab ghalat aata
   tha, 90% dafa wajah ye thi ke ghalat chunk retrieve hua — LLM ne to jo mila
   uspe theek kaam kiya.

2. **Chunk size ek trade-off hai, "best value" nahi hoti.** _<!-- apne experiments likhein -->_

3. **Grounding ke liye prompt kaafi nahi.** Threshold gate deterministic hai —
   wo code hai, model ka faisla nahi. _<!-- apna tajurba likhein -->_

4. **Threshold calibration data-specific hai.** _<!-- apne scores likhein -->_

5. _<!-- aur points add karein -->_

---

## AI Usage

Is project mein AI tools ka istemal [`AI_USAGE.md`](AI_USAGE.md) mein
tafseel se document kiya gaya hai.

---

## License

Educational project — InnoViast Internship Program, Week 4.
Knowledge base ke documents **fictional** hain ("Nexora Technologies") aur
sirf demonstration ke liye banaye gaye hain.
