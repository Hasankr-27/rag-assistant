# RAG Assistant: Local Q&A over Lecture Notes

A retrieval-augmented generation (RAG) assistant that answers questions about PDF lecture notes, cites the page it used, and says *"this is not in the notes"* instead of making things up. Everything runs locally with [Ollama](https://ollama.com): no API keys, no data leaves the machine.

Built from scratch without RAG frameworks (no LangChain, no vector database) to understand every step: chunking, embeddings, BM25, rank fusion, query expansion, LLM-based filtering, map-reduce summarization and evaluation.

![Screenshot](docs/ekran.png)

## Features

- **Upload several PDFs** and ask questions across all of them
- **Cited answers:** every answer points to the file and page it came from
- **Refuses when unsure:** questions outside the notes get *"not in the notes"* instead of a hallucinated answer
- **Whole-document summary** with page ranges, generated once and cached
- **Hybrid search:** semantic (embeddings) and keyword (BM25) search combined
- **Measured:** a 24-question test set compares retrieval strategies

## How it works

```mermaid
flowchart LR
    Q[Question] --> E[Query expansion<br/>qwen2.5 adds technical terms]
    E --> S1[Semantic search<br/>bge-m3 + cosine]
    E --> S2[Keyword search<br/>BM25]
    S1 --> F[Reciprocal Rank Fusion<br/>top 5 chunks]
    S2 --> F
    F --> SEL{Chunk selection<br/>qwen2.5: which ones help?}
    SEL -- none --> NO[Not in the notes]
    SEL -- some --> A[Answer with citations<br/>qwen2.5, temperature 0]
```

1. **Indexing:** PDFs are split into ~800-character chunks with 150-character overlap. Each chunk keeps its file name and page number. `bge-m3` turns each chunk into a 1024-dimensional vector.
2. **Query expansion:** The model adds related technical terms to the question (*"how do I keep my program from crashing"* → *"exception handling, error handling"*). These terms are used **only for search**, never in the answer.
3. **Hybrid search:** Cosine similarity over embeddings and a hand-written BM25 run in parallel; their rankings are merged with Reciprocal Rank Fusion.
4. **Chunk selection:** The model is asked *which* of the retrieved chunks actually help answer the question. If none do, the system replies that the answer is not in the notes.
5. **Answer:** The model answers using only the selected chunks and cites them as `[1]`, `[2]`.

## Evaluation

24 questions over two weeks of Turkish C# lecture notes:

- **Direct:** asked with the notes' own words (*"What is StreamReader?"*)
- **Paraphrased:** same meaning, different words (*"a variable that holds a memory address"* → pointers)
- **Not in notes:** unrelated or trick questions (*"How much does try-catch slow down a program?"*)

A question counts as correct if the model selects a chunk from the expected page, or, for *not in notes* questions, selects nothing.

| Setup | Direct | Paraphrased | Not in notes | Overall | Time / question |
|---|---|---|---|---|---|
| Semantic search only | 90% | 30% | 100% | 67% | 0.6 s |
| Hybrid (semantic + BM25) | 90% | 40% | 100% | 71% | 0.7 s |
| **Hybrid + query expansion** | **90%** | **60%** | **100%** | **79%** | 1.4 s |

Query expansion doubled the success rate on paraphrased questions at the cost of one extra model call. With only 24 questions, one question is ~4 points, so the semantic vs. hybrid difference is not conclusive. Full per-question results are in [`degerlendirme_sonuclari.md`](degerlendirme_sonuclari.md).

## Engineering notes

Problems found while building this, and what fixed them:

- **A fixed similarity threshold did not generalize.** A cutoff of 0.56 picked from three questions worked on one PDF and rejected every correct answer on another (correct chunks scored 0.51). Short questions score lower than full sentences. → Replaced with an LLM relevance check.
- **"Are these sources sufficient? YES/NO" failed with multiple PDFs.** With 4 irrelevant chunks and 1 relevant one, the model answered NO. → Asked *"which sources help?"* instead and kept only those.
- **The model refused paraphrased questions for a correct reason.** It was told not to use its own knowledge, and the retrieved chunks never said "crash". → Query expansion uses the model's knowledge for *finding* pages, not for answering.
- **Keyword search alone gets fooled.** Pages containing `try`/`catch` inside unrelated code scored highest on BM25. Semantic search and the selection step filtered them out.
- **Evaluation took 19 s per question.** `ollama ps` showed the embedding and chat models evicting each other from GPU memory on every call. Running `bge-m3` on CPU (`num_gpu: 0`) let both stay loaded: **1.2 s per question, ~16× faster**, identical results.
- **Turkish text:** BM25 uses the first 5 letters of each word as a stem (*göstericiler → göste*), keeps full words too so *StreamReader* and *StreamWriter* stay distinct, removes question words, and fixes Python's `lower()` for Turkish *I/İ*.

## Setup

Requirements: Python 3.12+, [Ollama](https://ollama.com), ~8 GB RAM.

```bash
git clone https://github.com/Hasankr-27/rag-assistant.git
cd rag-assistant
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt

ollama pull qwen2.5:7b          # answers, selection, expansion (~4.7 GB)
ollama pull bge-m3              # embeddings (~1.2 GB)
```

## Usage

```bash
python -m streamlit run app.py
```

Upload PDFs in the sidebar, click **Vektöre çevir** (index), then ask questions. **Özet çıkar** creates a summary of a whole document.

Run the evaluation:

```bash
python adim9_degerlendirme.py                 # all three setups
python adim9_degerlendirme.py --ayar hibrit   # one setup
```

## Project structure

The files are numbered in the order they were built; each one adds a step on top of the previous ones.

| File | Purpose |
|---|---|
| `adim1_parcalama.py` | PDF reading and chunking |
| `adim2_arama.py` | Embeddings, vector storage, semantic search, multi-PDF index |
| `adim3_cevap.py` | Answer generation with citations (command line) |
| `adim5_hibrit.py` | BM25 and Reciprocal Rank Fusion |
| `adim6_kontrol.py` | LLM-based chunk selection |
| `adim7_genisletme.py` | Query expansion |
| `adim8_ozet.py` | Map-reduce summarization with caching |
| `adim9_degerlendirme.py` | Evaluation script |
| `test_seti.json` | Evaluation questions with expected pages |
| `app.py` | Streamlit interface |

## Limitations and next steps

- Scanned (image-only) PDFs are not supported; text must be extractable.
- The test set is small (24 questions) and written by the author.
- Each question takes three model calls; a smaller model for expansion and selection could cut latency.
- Planned: FastAPI service, Docker setup, integration as a skill in my local AI agent.

---

## Türkçe özet

Ders notu PDF'lerine soru sorulabilen, cevabın hangi sayfadan geldiğini gösteren ve notlarda olmayan sorulara uydurmak yerine *"notlarda geçmiyor"* diyen bir RAG asistanı. Tamamen yerel çalışır (Ollama), hazır RAG kütüphanesi kullanılmadan sıfırdan yazılmıştır.

Sistem; soruyu teknik terimlerle genişletip anlam araması (bge-m3) ve kelime araması (BM25) yapar, sonuçları RRF ile birleştirir, modele hangi parçaların işe yaradığını seçtirir ve sadece onlarla kaynak göstererek cevap yazar. 24 soruluk test setinde genel başarı %67'den %79'a, farklı kelimelerle sorulan sorularda %30'dan %60'a çıkmıştır. Notlarda olmayan soruların tamamında doğru şekilde "yok" demiştir.

Hasan Kara · Fırat Üniversitesi Yazılım Mühendisliği
