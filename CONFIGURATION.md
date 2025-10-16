# Configuration Guide - Deep Research Agent

This guide explains all configurable parameters in the workflow.

## 🔧 Core Configuration

### Research Parameters

```javascript
// File: Init State node
{
  "iteration_count": 0,        // Starting iteration
  "max_iterations": 15,        // Maximum research loops
  "relevance_threshold": 0.6,  // Minimum relevance score (0.0-1.0)
  "plan_size_min": 4,         // Minimum steps in plan
  "plan_size_max": 8          // Maximum steps in plan
}
```

### OpenAI Models

```javascript
// Idea Generation & Refinement
{
  "model": "gpt-4o",
  "temperature": 0.7,          // Creativity (0.0-2.0)
  "max_tokens": 1000,          // Response length limit
  "response_format": "json_object"
}

// Planning & Concept Extraction
{
  "model": "gpt-4o",
  "temperature": 0.4,          // More focused
  "response_format": "json_object"
}

// Tool Routing
{
  "model": "gpt-4o",
  "temperature": 0.2,          // Deterministic
  "response_format": "json_object"
}

// Digest & Analysis
{
  "model": "gpt-4o",
  "temperature": 0.3,
  "response_format": "json_object"
}

// Article Writing
{
  "model": "gpt-4o",
  "temperature": 0.7,          // Creative writing
  "max_tokens": 3000
}

// Image Generation
{
  "model": "dall-e-3",
  "size": "1024x1024",
  "quality": "hd"             // "standard" or "hd"
}
```

### Cost Optimization Options

```javascript
// Use cheaper models for non-critical tasks
{
  // For digests, routing, extraction
  "model": "gpt-4o-mini",
  "temperature": 0.3
}

// Reduce max tokens
{
  "max_tokens": 500  // Instead of 1000-3000
}

// Lower iteration count
{
  "max_iterations": 10  // Instead of 15
}
```

## 📊 Vector Database Configuration

### Qdrant Settings

```javascript
// Novelty Check node
{
  "mode": "load",
  "collection": "research_ideas",
  "topK": 5,                   // Number of similar items to retrieve
  "scoreThreshold": 0.15       // Duplicate threshold
}

// Upsert node
{
  "mode": "insert",
  "collection": "research_ideas"
}
```

### Novelty Thresholds

```javascript
// In your custom logic
{
  "duplicate_threshold": 0.15,    // ≤0.15 = sure duplicate
  "borderline_threshold": 0.30,   // ≤0.30 = borderline (use LLM judge)
  "novel_threshold": 0.30         // >0.30 = novel
}
```

### Alternative Vector Stores

#### Pinecone
```javascript
{
  "mode": "load",
  "pineconeIndex": "research-ideas",
  "namespace": "production",
  "topK": 5
}
```

#### Weaviate
```javascript
{
  "className": "ResearchIdeas",
  "limit": 5
}
```

## 🔍 Research Tools Configuration

### Web Search (Serper)

```javascript
// Web Search node
{
  "url": "https://google.serper.dev/search",
  "method": "POST",
  "body": {
    "q": "{{ query }}",
    "num": 10,                   // Number of results
    "gl": "us",                  // Geolocation
    "hl": "en"                   // Language
  }
}
```

### ArXiv Search

```javascript
// ArXiv node
{
  "url": "http://export.arxiv.org/api/query",
  "params": {
    "search_query": "all:{{ query }}",
    "max_results": 10,
    "sortBy": "relevance",       // or "lastUpdatedDate"
    "sortOrder": "descending"
  }
}
```

### Wikipedia Search

```javascript
// Wikipedia node
{
  "url": "https://en.wikipedia.org/w/api.php",
  "params": {
    "action": "query",
    "list": "search",
    "srsearch": "{{ query }}",
    "format": "json",
    "srlimit": 5,                // Number of results
    "srwhat": "text"             // Search in full text
  }
}
```

### Europe PMC (EBI)

```javascript
// Europe PMC node
{
  "url": "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
  "params": {
    "query": "{{ query }}",
    "format": "json",
    "pageSize": 10,
    "resultType": "core"         // or "lite"
  }
}
```

## 📝 Prompt Templates

### System Prompts

#### Idea Generator
```
You are a creative research idea generator. 
Generate a refined, specific research idea based on the given topic.

Focus on:
- Novelty and originality
- Practical applicability
- Clear research questions
- Measurable outcomes

Return JSON with:
{
  "idea": "specific research angle",
  "rationale": "why this is interesting"
}
```

#### Research Planner
```
You are a research planner. 
Create a step-by-step research plan.

Guidelines:
- 4-8 concrete, actionable steps
- Each step should be specific and measurable
- Order steps logically
- Consider multiple information sources
- Include validation steps

Return JSON with:
{
  "steps": [
    "Step 1: Specific action",
    "Step 2: Next action",
    ...
  ]
}
```

#### Tool Router
```
You are a tool router. 
Analyze the research task and determine which tool to use.

Available tools:
- WEB_SEARCH: General web search, news, recent information
- ARXIV: Academic papers, scientific research
- WIKIPEDIA: General knowledge, definitions, overviews
- SCRAPE_URLS: Extract content from specific URLs
- EBI: Life sciences, medical research
- LLM_ONLY: Pure reasoning, synthesis, analysis

Return JSON with:
{
  "tool": "TOOL_NAME",
  "query": "specific query for the tool",
  "reasoning": "why this tool is best"
}
```

#### Digest Specialist
```
You are a research digest specialist. 
Analyze research results and create a structured digest.

Evaluate:
- Relevance to research question (0.0-1.0)
- Quality of information
- Source credibility
- Key insights

Return JSON with:
{
  "summary": "brief summary (2-3 sentences)",
  "key_points": ["point 1", "point 2", ...],
  "sources": ["source 1", "source 2", ...],
  "relevance": 0.85  // 0.0-1.0 score
}
```

#### Article Writer (v1)
```
You are a professional journalist.
Transform this research report into an engaging, well-structured article.

Style guidelines:
- Write for general audience
- Use clear, accessible language
- Include proper headings (H2, H3)
- Use lists and emphasis
- Add engaging introduction
- Conclude with key takeaways
- Cite sources properly

Use markdown formatting.
```

#### Article Editor (v2)
```
You are an editor refining a research article.

Improve:
- Flow and coherence
- Clarity of explanations
- Engagement and readability
- Transitions between sections
- Conclusion strength

Maintain:
- Factual accuracy
- Source citations
- Markdown formatting
- Professional tone
```

## 🎨 Output Configuration

### File Structure

```javascript
// Output directory structure
{
  "base_path": "/data/articles/",
  "directory_format": "YYYY-MM-DD-{uuid}",
  "files": {
    "report": "research_report.md",
    "article": "article.md",
    "docusaurus": "index.mdx",
    "image": "image.png",
    "metadata": "metadata.json"
  }
}
```

### Docusaurus Front Matter

```javascript
// Front matter template
{
  "title": "{{ extracted_title }}",
  "description": "{{ article_excerpt }}",
  "slug": "{{ url_safe_slug }}",
  "authors": ["research-agent"],
  "tags": ["{{ auto_generated_tags }}"],
  "date": "{{ YYYY-MM-DD }}",
  "image": "./image.png",
  "keywords": ["{{ seo_keywords }}"]
}
```

### Image Generation

```javascript
// DALL-E 3 parameters
{
  "model": "dall-e-3",
  "size": "1024x1024",         // or "1792x1024", "1024x1792"
  "quality": "hd",             // or "standard"
  "style": "vivid",            // or "natural"
  "n": 1                       // Number of images
}
```

## 🔄 Loop Control

### Research Loop Conditions

```javascript
// Continue loop when ALL conditions are true:
{
  "has_response": false,           // No final answer yet
  "has_plan_steps": true,          // Plan has remaining steps
  "below_max_iterations": true,    // Under iteration limit
  "timeout_not_reached": true      // Optional: time limit
}
```

### Exit Conditions

```javascript
// Stop research when ANY condition is true:
{
  "has_final_response": true,      // LLM provided conclusion
  "plan_empty": true,              // No more steps
  "max_iterations_reached": true,  // Hit iteration limit
  "timeout": true,                 // Optional: time limit
  "error_threshold": true          // Optional: too many errors
}
```

## ⚙️ Advanced Settings

### Retry Logic

```javascript
// Add to HTTP Request nodes
{
  "options": {
    "retry": {
      "maxRetries": 3,
      "retryInterval": 1000,    // milliseconds
      "retryOnHttpStatus": [429, 500, 502, 503, 504]
    }
  }
}
```

### Timeout Settings

```javascript
// Add to HTTP Request nodes
{
  "options": {
    "timeout": 30000             // 30 seconds
  }
}
```

### Batch Processing

```javascript
// Add to nodes for rate limiting
{
  "options": {
    "batching": {
      "batch": {
        "batchSize": 5,
        "batchInterval": 2000    // milliseconds between batches
      }
    }
  }
}
```

## 📊 Monitoring & Logging

### Add Custom Metrics

```javascript
// Add to Function nodes
const metrics = {
  node_name: "{{ node.name }}",
  execution_time: Date.now() - startTime,
  tokens_used: $json.usage?.total_tokens || 0,
  cost_estimate: tokens * 0.00001,
  timestamp: new Date().toISOString()
};

// Send to monitoring service
```

### Error Handling

```javascript
// Wrap in try-catch
try {
  // Your logic here
  return [{json: result}];
} catch (error) {
  return [{
    json: {
      error: true,
      message: error.message,
      node: "{{ node.name }}",
      timestamp: new Date().toISOString()
    }
  }];
}
```

## 🔐 Security Settings

### API Key Management

```javascript
// Use environment variables
{
  "openai_key": "{{ $env.OPENAI_API_KEY }}",
  "qdrant_key": "{{ $env.QDRANT_API_KEY }}",
  "serper_key": "{{ $env.SERPER_API_KEY }}"
}
```

### Input Validation

```javascript
// Add validation to Init State
const topic = $input.first().json.topic;

if (!topic || topic.length < 10) {
  throw new Error("Topic must be at least 10 characters");
}

if (topic.length > 500) {
  throw new Error("Topic too long (max 500 characters)");
}
```

## 📈 Performance Tuning

### Parallel Execution

```javascript
// Enable parallel tool execution
{
  "executeOnce": false,
  "parallelProcessing": true,
  "maxParallelExecutions": 3
}
```

### Caching Strategy

```javascript
// Add caching layer
const cacheKey = `research_${hash(topic)}`;
const cached = await getFromCache(cacheKey);

if (cached && cached.age < 86400) {  // 24 hours
  return cached.data;
}
```

## 📋 Presets

### Quick Preset: Fast Research

```javascript
{
  "max_iterations": 8,
  "model": "gpt-4o-mini",
  "relevance_threshold": 0.5,
  "temperature": 0.3,
  "topK": 3
}
```

### Preset: Deep Research

```javascript
{
  "max_iterations": 20,
  "model": "gpt-4o",
  "relevance_threshold": 0.7,
  "temperature": 0.6,
  "topK": 10
}
```

### Preset: Cost-Optimized

```javascript
{
  "max_iterations": 10,
  "model": "gpt-4o-mini",
  "relevance_threshold": 0.6,
  "temperature": 0.4,
  "max_tokens": 500,
  "image_quality": "standard"
}
```

---

**Need help configuring?** Check the [main documentation](./README.md) or [open an issue](https://github.com/your-repo/issues).
