# Goal

Plan → execute research via tools → digest → replan → stop → generate report → article → image → Docusaurus post.

# Prereqs

* **OpenAI** (Chat + Images)
* **Vector DB** (Qdrant/Pinecone/Weaviate) to replace FAISS
* (Optional) **Mongo** for articles/images; **Langfuse** telemetry; filesystem/S3 volume for artifacts

# Workflow (single n8n workflow)

1. **Trigger** (Manual/Webhook) → input `topic`.
2. **Init State (Function)** → session_id, plan=[], iteration_count=0.
3. **VectorDB Ensure + Load Seeds** (HTTP).
4. **Generate Idea** (OpenAI Chat) → refine (OpenAI Chat) → extract text.
5. **Novelty Check**

   * VectorDB similarity; thresholds: **≤0.15 duplicate**, **≤0.30 borderline → LLM judge**.
   * If novel: upsert to VectorDB.
6. **Concept Extract** (OpenAI Chat) → Title/Purpose/Rationale + 4–6 questions.
7. **Planner** (OpenAI Chat → JSON `{steps}`) → `state.plan`.
8. **Research Loop** (While `response == null` & `plan.length > 0` & `iteration_count < 15`)

   * Pick first step `task`.
   * **Tool Router** (OpenAI Chat) → one of:

     * **WEB_SEARCH** (Serper/Brave/Bing via HTTP or OpenAI Search)
     * **SCRAPE_URLS** (HTTP → HTML Extract → chunk → rank)
     * **ARXIV** (HTTP API)
     * **EBI/Europe PMC** (HTTP API)
     * **WIKIPEDIA** (HTTP API)
     * **LLM_ONLY**
   * **Digest** (OpenAI Chat → JSON `{summary,key_points,sources,relevance}`).
   * If `relevance ≥ 0.6` add to `past_steps`; else note “skipped”.
   * **Replan** (OpenAI Chat → XOR JSON: `{response}` **or** `{steps}`) → update `state`.
   * `iteration_count += 1`.
9. **Stop** when response/empty plan/limit.
10. **Research Report** (OpenAI Chat → JSON) → `.text` builder (Function).
11. **Article v1** (journalist prompt, OpenAI Chat) → strip backticks (Function) → **Article v2** (refine, OpenAI Chat).
12. **Persist**: write `article.md`, `research_report.md` to `/data/articles/<date>-<uuid>/` (+ optional Mongo).
13. **Image**: prompt (OpenAI Chat) → DALL·E 3 (Images) → `image.png`.
14. **Docusaurus Post**: front matter (OpenAI Chat → JSON) → write `<slug>/index.mdx` and copy `image.png`.

# Minimal Data Contracts

* **Digest**:

```json
{"summary":"...", "key_points":["..."], "sources":["..."], "relevance":0.0}
```

* **Replan (XOR)**:

```json
{"response":"..."}  // OR  {"steps":["..."]}
```

* **Report**:

```json
{"introduction":"...", "research_steps":["..."], "main_body":"...", "conclusion":"...", "sources":["..."]}
```

# Notes

* Enforce JSON mode for OpenAI; validate XOR in a Function node.
* Use thresholds: **0.15** (sure duplicate), **0.30** (borderline + LLM judge).
* Mount `/data` volume; add simple retry/backoff on HTTP.
