# Architecture Overview - Deep Research Agent

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        DEEP RESEARCH AGENT                          │
│                     n8n Workflow Automation                         │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ PHASE 1: INITIALIZATION & IDEA GENERATION                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  [Manual Trigger] ──> [Init State] ──> [Generate Idea (GPT-4o)]   │
│        │                   │                    │                   │
│        │              Create Session       Brainstorm               │
│        │              State Object         Research Angle           │
│        │                   │                    │                   │
│        └───────────────────┴────────────────────┘                   │
│                              │                                       │
│                              ▼                                       │
│                   [Refine Idea (GPT-4o)]                            │
│                              │                                       │
│                  Sharpen Research Question                          │
│                              │                                       │
└──────────────────────────────┼───────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│ PHASE 2: NOVELTY CHECK & VECTOR DB                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│                   [Novelty Check - Qdrant]                          │
│                              │                                       │
│                   Query Vector Database                             │
│                   with Research Idea                                │
│                              │                                       │
│         ┌────────────────────┴────────────────────┐                │
│         ▼                                          ▼                 │
│  Score ≤ 0.15                              Score > 0.30             │
│  [Duplicate]                               [Novel - Continue]       │
│         │                                          │                 │
│         └──> LLM Judge                             └──> [Upsert]     │
│         (0.15 < score ≤ 0.30)                      Store in VectorDB│
│                                                                     │
└──────────────────────────────────────────┬─────────────────────────┘
                                           │
                                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│ PHASE 3: CONCEPT EXTRACTION & PLANNING                             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│           [Concept Extract (GPT-4o)]                                │
│                      │                                              │
│           Extract: Title, Purpose,                                  │
│           Rationale, Questions (4-6)                                │
│                      │                                              │
│                      ▼                                              │
│              [Planner (GPT-4o)]                                     │
│                      │                                              │
│           Generate 4-8 Research Steps                               │
│                      │                                              │
│                      ▼                                              │
│           [Merge Plan to State]                                     │
│                      │                                              │
│           Update Session State:                                     │
│           - plan: [step1, step2, ...]                               │
│           - concepts: {...}                                         │
│           - iteration_count: 0                                      │
│                                                                     │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│ PHASE 4: RESEARCH LOOP (Max 15 Iterations)                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│                [Research Loop Condition]                            │
│                         │                                           │
│        ┌────────────────┼────────────────┐                         │
│        │                │                │                         │
│        ▼                ▼                ▼                         │
│   response=null?   plan.length>0?   iteration<15?                 │
│                         │                                           │
│             ┌───────── ALL TRUE ──────┐                            │
│             │                          │                            │
│             ▼                          ▼                            │
│      [Continue Loop]            [Exit to Report]                   │
│             │                                                       │
│             ▼                                                       │
│      [Pick Current Task]                                            │
│             │                                                       │
│      Take first step from plan                                      │
│             │                                                       │
│             ▼                                                       │
│      [Tool Router (GPT-4o)]                                         │
│             │                                                       │
│      Analyze task, select tool                                      │
│      Return: {tool, query, reasoning}                               │
│             │                                                       │
│             ▼                                                       │
│       [Tool Switch]                                                 │
│             │                                                       │
│    ┌────────┼────────┬────────┬────────┬────────┐                 │
│    │        │        │        │        │        │                  │
│    ▼        ▼        ▼        ▼        ▼        ▼                  │
│  [Web]  [ArXiv] [Wiki]  [Scrape] [EBI] [LLM]                      │
│  Search  Papers  Search  URLs    PMC   Only                        │
│    │        │        │        │        │        │                  │
│    └────────┴────────┴────────┴────────┴────────┘                 │
│                      │                                              │
│                      ▼                                              │
│            [Digest Results (GPT-4o)]                                │
│                      │                                              │
│         Create structured digest:                                   │
│         - summary                                                   │
│         - key_points                                                │
│         - sources                                                   │
│         - relevance (0.0-1.0)                                       │
│                      │                                              │
│                      ▼                                              │
│         [Update State with Digest]                                  │
│                      │                                              │
│         ┌────────────┴────────────┐                                │
│         ▼                          ▼                                │
│  relevance ≥ 0.6            relevance < 0.6                        │
│  Add to past_steps          Mark as skipped                        │
│         │                          │                                │
│         └────────────┬─────────────┘                               │
│                      │                                              │
│                      ▼                                              │
│              [Replan (GPT-4o)]                                      │
│                      │                                              │
│         Review progress, decide:                                    │
│         Continue OR Conclude                                        │
│                      │                                              │
│         ┌────────────┴────────────┐                                │
│         ▼                          ▼                                │
│   {steps: [...]}           {response: "..."}                       │
│   Continue research        Final answer                            │
│         │                          │                                │
│         ▼                          ▼                                │
│   [Process Replan]          [Process Replan]                       │
│         │                          │                                │
│   Update plan,              Set response,                          │
│   increment counter         clear plan                             │
│         │                          │                                │
│         └────────────┬─────────────┘                               │
│                      │                                              │
│                      ▼                                              │
│              [Loop Back to Condition]                               │
│                                                                     │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                          Loop Exits
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│ PHASE 5: OUTPUT GENERATION                                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│          [Generate Research Report (GPT-4o)]                        │
│                      │                                              │
│          Synthesize all research into                               │
│          structured report:                                         │
│          - introduction                                             │
│          - research_steps                                           │
│          - main_body                                                │
│          - conclusion                                               │
│          - sources                                                  │
│                      │                                              │
│                      ▼                                              │
│            [Build Report Text]                                      │
│                      │                                              │
│          Format as markdown document                                │
│                      │                                              │
│                      ▼                                              │
│          [Generate Article v1 (GPT-4o)]                             │
│                      │                                              │
│          Transform to journalist style:                             │
│          - Engaging introduction                                    │
│          - Clear sections                                           │
│          - Accessible language                                      │
│          - Professional tone                                        │
│                      │                                              │
│                      ▼                                              │
│              [Strip Backticks]                                      │
│                      │                                              │
│          Clean markdown formatting                                  │
│                      │                                              │
│         ┌────────────┴────────────┐                                │
│         │                          │                                │
│         ▼                          ▼                                │
│   [Refine Article v2]      [Generate Image Prompt]                 │
│   (GPT-4o)                 (GPT-4o)                                 │
│         │                          │                                │
│   Edit for clarity,        Create DALL-E prompt                    │
│   flow, engagement         for header image                        │
│         │                          │                                │
│         │                          ▼                                │
│         │                [Generate Image (DALL-E 3)]               │
│         │                          │                                │
│         │                  Create HD image                          │
│         │                  1024x1024                                │
│         │                          │                                │
│         │                          ▼                                │
│         │            [Generate Docusaurus Front Matter]             │
│         │            (GPT-4o)                                       │
│         │                          │                                │
│         │               Create SEO-optimized                        │
│         │               metadata: title, tags,                      │
│         │               description, date, slug                     │
│         │                          │                                │
│         └────────────┬─────────────┘                               │
│                      │                                              │
│                      ▼                                              │
│            [Prepare Final Output]                                   │
│                      │                                              │
│          Combine all artifacts:                                     │
│          - Research report                                          │
│          - Polished article                                         │
│          - Docusaurus post                                          │
│          - Image URL                                                │
│          - Metadata                                                 │
│          - Statistics                                               │
│                                                                     │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
                         ┌──────────┐
                         │ COMPLETE │
                         └──────────┘
```

## 🔄 Data Flow

```
Input (Topic)
    │
    ▼
Session State
    │
    ├─> topic: string
    ├─> sessionId: string
    ├─> plan: string[]
    ├─> past_steps: object[]
    ├─> iteration_count: number
    ├─> response: string | null
    └─> concepts: object
        ├─> title
        ├─> purpose
        ├─> rationale
        └─> questions[]
    │
    ▼
Research Loop
    │
    ├─> Current Task → Tool Selection → Execution
    │   │
    │   └─> Results → Digest
    │       ├─> summary
    │       ├─> key_points[]
    │       ├─> sources[]
    │       └─> relevance (0.0-1.0)
    │
    └─> Accumulate in past_steps[]
        │
        └─> Replan based on progress
            ├─> Continue: new steps[]
            └─> Conclude: final response
    │
    ▼
Output Generation
    │
    ├─> Research Report (JSON → Markdown)
    ├─> Article v1 → v2 (Markdown)
    ├─> Image (URL from DALL-E)
    └─> Docusaurus Post (Front matter + Article)
    │
    ▼
Final Output
    ├─> reportText: string
    ├─> article: string
    ├─> docusaurusPost: string
    ├─> imageUrl: string
    ├─> frontMatter: object
    ├─> iterations: number
    └─> research_steps_completed: number
```

## 🛠️ Technology Stack

```
┌─────────────────────────────────────────┐
│           Workflow Engine               │
│              n8n v1.0+                  │
└─────────────────────────────────────────┘
                    │
      ┌─────────────┼─────────────┐
      │             │             │
      ▼             ▼             ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│ OpenAI   │ │ Vector   │ │ External │
│          │ │ Database │ │ APIs     │
├──────────┤ ├──────────┤ ├──────────┤
│ GPT-4o   │ │ Qdrant   │ │ Serper   │
│ DALL-E 3 │ │ Pinecone │ │ ArXiv    │
│          │ │ Weaviate │ │ Wikipedia│
│          │ │          │ │ EBI/PMC  │
└──────────┘ └──────────┘ └──────────┘
```

## 📊 State Management

```
┌─────────────────────────────────────────────────────────┐
│                   Session State                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────────────────────────┐ │
│  │ Core Properties                                  │ │
│  ├──────────────────────────────────────────────────┤ │
│  │ • topic          : string                        │ │
│  │ • sessionId      : string                        │ │
│  │ • iteration_count: number (0-15)                 │ │
│  │ • response       : string | null                 │ │
│  │ • novelty_score  : number (0.0-1.0)              │ │
│  └──────────────────────────────────────────────────┘ │
│                                                         │
│  ┌──────────────────────────────────────────────────┐ │
│  │ Research Plan                                    │ │
│  ├──────────────────────────────────────────────────┤ │
│  │ plan: [                                          │ │
│  │   "Research step 1",                             │ │
│  │   "Research step 2",                             │ │
│  │   ...                                            │ │
│  │ ]                                                │ │
│  └──────────────────────────────────────────────────┘ │
│                                                         │
│  ┌──────────────────────────────────────────────────┐ │
│  │ Completed Research                               │ │
│  ├──────────────────────────────────────────────────┤ │
│  │ past_steps: [                                    │ │
│  │   {                                              │ │
│  │     task: string,                                │ │
│  │     digest: {                                    │ │
│  │       summary: string,                           │ │
│  │       key_points: string[],                      │ │
│  │       sources: string[],                         │ │
│  │       relevance: number                          │ │
│  │     },                                           │ │
│  │     timestamp: ISO string                        │ │
│  │   },                                             │ │
│  │   ...                                            │ │
│  │ ]                                                │ │
│  └──────────────────────────────────────────────────┘ │
│                                                         │
│  ┌──────────────────────────────────────────────────┐ │
│  │ Extracted Concepts                               │ │
│  ├──────────────────────────────────────────────────┤ │
│  │ concepts: {                                      │ │
│  │   title: string,                                 │ │
│  │   purpose: string,                               │ │
│  │   rationale: string,                             │ │
│  │   questions: string[]                            │ │
│  │ }                                                │ │
│  └──────────────────────────────────────────────────┘ │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## 🎯 Decision Points

```
1. Novelty Check
   ├─ Score ≤ 0.15 → Duplicate (skip or generate alternative)
   ├─ 0.15 < Score ≤ 0.30 → Borderline (LLM judge)
   └─ Score > 0.30 → Novel (continue)

2. Tool Selection
   ├─ "recent events" → WEB_SEARCH
   ├─ "academic research" → ARXIV
   ├─ "general knowledge" → WIKIPEDIA
   ├─ "specific URL" → SCRAPE_URLS
   ├─ "medical/life sciences" → EBI/PMC
   └─ "synthesis/analysis" → LLM_ONLY

3. Relevance Filter
   ├─ relevance ≥ 0.6 → Add to past_steps
   └─ relevance < 0.6 → Mark as skipped

4. Loop Continuation
   ├─ response != null → Exit (has answer)
   ├─ plan.length == 0 → Exit (no more steps)
   ├─ iteration_count ≥ 15 → Exit (max iterations)
   └─ Otherwise → Continue loop

5. Replan Decision
   ├─ Sufficient information → {response: "..."}
   └─ Need more research → {steps: [...]}
```

## 🔒 Error Handling Flow

```
┌─────────────────────────────────────────┐
│           Error Detection               │
└─────────────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
    ▼             ▼             ▼
[API Error]  [Timeout]    [Invalid JSON]
    │             │             │
    └─────────────┼─────────────┘
                  │
                  ▼
        ┌─────────────────┐
        │  Retry Logic    │
        │  (max 3 times)  │
        └─────────────────┘
                  │
         ┌────────┴────────┐
         │                 │
         ▼                 ▼
    [Success]        [Max Retries]
         │                 │
         │                 ▼
         │         [Fallback Action]
         │                 │
         │        ┌────────┴────────┐
         │        │                 │
         │        ▼                 ▼
         │   [Skip Step]      [Use Default]
         │        │                 │
         └────────┴─────────────────┘
                  │
                  ▼
            [Continue Workflow]
```

## 📈 Scaling Considerations

```
Single Topic Research
    └─ Current architecture (linear)

Multiple Topics (Batch)
    └─ Add Loop Over Items node
    └─ Process topics in parallel (up to 5)

Continuous Research
    └─ Replace Manual Trigger with Schedule
    └─ Add topic generation logic
    └─ Store results in database

High Volume
    └─ Add queue system (Redis/Bull)
    └─ Distribute across multiple n8n instances
    └─ Implement rate limiting
    └─ Cache vector DB queries
```

---

**Visual Tools Used:**
- ASCII art for maximum compatibility
- Box drawing characters for clean structure
- Arrows for clear data flow
- Indentation for hierarchy

**For interactive diagrams:**
- Import into Mermaid.js
- Use draw.io for editing
- Generate flowcharts from workflow JSON
