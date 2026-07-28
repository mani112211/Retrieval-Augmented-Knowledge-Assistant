# AI Usage Disclosure

> InnoViast Working Rule: *"You may use AI tools for ideation, debugging, UI
> suggestions, and documentation, but you must understand and explain your own
> work."*
>
> Ye file iman-dari se batati hai ke AI kahan istemal hua, kahan nahi, aur
> maine har hisse ko kaise samjha aur verify kiya.

---

## Tools Used

| Tool | Purpose |
|---|---|
| Claude (Claude Code) | Architecture planning, initial code scaffold, documentation drafting |
| _<!-- agar aur koi tool use kiya to yahan add karein -->_ | |

---

## Where AI Was Used

### 1. Architecture & Design Discussion

Maine AI ke saath RAG pipeline ke design par baat ki — chunking strategy,
embedding model ka intekhab, aur fallback ka mechanism. Do ahem faisle isi
discussion se nikle:

**Faisla 1 — Local embeddings ke bajaye API embeddings.**
Pehla plan `sentence-transformers` tha (offline, free). AI ne nishandehi ki ke
wo PyTorch par depend karta hai (~2.5 GB) jo Streamlit Community Cloud ke free
tier ki memory limit mein mushkil se chalega. Maine ye trade-off khud verify
kiya aur Gemini embeddings choose kiye — install halka, deploy reliable, aur
free tier mein cost bhi zero.

**Faisla 2 — Threshold gate LLM se pehle.**
Aam RAG tutorials har sawal par LLM call karte hain aur ummeed karte hain ke
model khud mana kar de. Hum ne retrieval ke baad, LLM se **pehle** score check
lagaya. Ye deterministic hai — code ka faisla hai, model ka nahi.

### 2. Initial Code Scaffold

Project ka pehla version AI ki madad se generate hua — module structure,
ChromaDB wrapper, Streamlit layout. Maine phir har module khud parha, chalaya,
aur samjha.

_<!-- Neeche apni modifications likhein — ye sab se ahem hissa hai -->_

**Maine khud jo changes kiye:**

- _<!-- misaal: chunk size 900 se 700 kiya kyunki policy sections chote hain -->_
- _<!-- misaal: threshold 0.50 se badal kar ___ kiya, kyunki testing mein... -->_
- _<!-- misaal: system prompt mein rule #7 (language matching) add kiya -->_
- _<!-- misaal: ___ bug fix kiya -->_

### 3. Sample Knowledge Base

"Nexora Technologies" ke 5 policy documents AI ne generate kiye. Ye **fictional**
hain — kisi asli company ka data nahi hai. Maine unhein parh kar verify kiya ke
facts aapas mein consistent hain (jaise laptop replacement ka 3-business-day
rule remote policy aur IT policy dono mein ek jaisa hai), taake multi-hop test
questions sach mein kaam karein.

### 4. Documentation

README aur architecture doc ka pehla draft AI-assisted tha. **Learning Outcomes**
aur **Evaluation Results** sections maine khud, apne asal experiments se bhare
hain — wo AI-generated nahi hain.

---

## Where AI Was NOT Used

- ❌ **Evaluation results** — 20 sawal maine khud chalaye, jawab khud parhe,
  aur CSV khud bhara. Koi score AI se nahi liya.
- ❌ **Threshold calibration** — ye number mere apne data se nikla. Maine
  in-scope aur out-of-scope sawalon ke scores note kiye aur beech ka point
  choose kiya.
- ❌ **Demo recording** — screen recording aur screenshots mere apne hain.
- ❌ **Learning outcomes** — mere apne observations hain.

---

## Verification — maine kaise confirm kiya ke mujhe samajh aa gaya

_<!-- Ye section khud bharein — mentors yahan se andaza lagate hain ke aapne
     sach mein samjha ya sirf paste kiya -->_

1. **Har module alag chala kar dekha.** Misaal ke tor par `chunker.py` ko
   directly chala kar dekha ke ek document kitne chunks mein toota aur overlap
   waqai kaam kar raha hai.
   _<!-- apna tajurba likhein -->_

2. **Parameters jaan bujh kar torey.** Threshold 0.9 kar ke dekha — sab kuch
   fallback ho gaya. Threshold 0.1 kar ke dekha — out-of-scope sawalon ke bhi
   jawab aane lage. Is se samajh aaya ke ye number kyun ahem hai.
   _<!-- apne experiments likhein -->_

3. **Deliberately break kiya.** _<!-- misaal: system prompt se citation rule
   hata kar dekha kya hota hai -->_

---

## Questions I Can Answer About This Code

_<!-- Ye apni tayyari ke liye hai — presentation mein ye sawal aa sakte hain.
     Har ek ka jawab khud likh kar practice karein. -->_

- Chunk overlap kyun zaroori hai? Agar 0 kar dein to kya hoga?
- `RETRIEVAL_DOCUMENT` aur `RETRIEVAL_QUERY` task types mein kya farq hai?
- Cosine distance aur cosine similarity mein kya rishta hai? Code mein kahan convert hota hai?
- Threshold gate LLM se pehle kyun hai, baad mein kyun nahi?
- Agar ek policy rule do chunks ke beech mein toot jaye to system kaise handle karta hai?
- Embeddings ko L2-normalize kyun kiya?
- Agar knowledge base 5 documents se 5,000 ho jaye to kya badalna parega?

---

## Honesty Statement

Is project ka har hissa maine samjha hai. AI ne pehla draft banaya, lekin
architecture ke faisle, parameter tuning, evaluation, aur debugging mera apna
kaam hai. Main is code ki har line ki wazahat kar sakta hoon.

_<!-- Naam aur date -->_

**Name:** _______________
**Date:** _______________
