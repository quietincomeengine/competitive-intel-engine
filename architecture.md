# Competitive Intelligence Engine — System Architecture

---

## 1. Modular Workflow

The pipeline is split into **5 sequential stages**, each independently testable and cacheable.

```
INPUT                  STAGE 1          STAGE 2           STAGE 3          STAGE 4          STAGE 5
─────────────────────────────────────────────────────────────────────────────────────────────────────
Company Name    ──►  Web Scraping  ──►  Data Extraction  ──►  Analysis   ──►  Synthesis  ──►  Report
Industry             & Ingestion       & Normalization       Modules         Engine          Renderer
3 Competitor URLs
```

### Stage 1 — Web Scraping & Ingestion

| Module              | Responsibility                                           |
|---------------------|----------------------------------------------------------|
| `url_fetcher`       | Fetch raw HTML/content from competitor URLs              |
| `sitemap_crawler`   | Discover pricing pages, about pages, blog, docs          |
| `snapshot_cache`    | Store raw fetches with timestamps to avoid re-scraping   |

**Key pages to target per competitor:**
- Homepage (messaging, hero copy, CTA)
- Pricing page (plans, tiers, feature gates)
- About/Team page (positioning, origin story)
- Blog/Resources (content strategy signals)
- Product/Features page (capability claims)

### Stage 2 — Data Extraction & Normalization

| Module                  | Responsibility                                        |
|-------------------------|-------------------------------------------------------|
| `html_to_markdown`      | Convert raw HTML to clean markdown for LLM input      |
| `content_chunker`       | Split large pages into token-safe chunks              |
| `metadata_extractor`    | Pull structured data: titles, meta tags, OG tags, schema.org |
| `normalizer`            | Standardize output into a unified `CompetitorProfile` schema |

**Output schema — `CompetitorProfile`:**
```json
{
  "company_name": "string",
  "url": "string",
  "pages_scraped": [
    {
      "page_type": "homepage | pricing | about | blog | features",
      "url": "string",
      "content_markdown": "string",
      "meta": { "title": "", "description": "", "og_tags": {} }
    }
  ],
  "scraped_at": "ISO8601"
}
```

### Stage 3 — Analysis Modules (Parallelizable)

Each module runs independently against the normalized data. These map 1:1 to report sections.

| Module ID | Report Section                     | Input                          |
|-----------|------------------------------------|--------------------------------|
| `A1`      | Company Overview                   | Homepage + About content       |
| `A2`      | Pricing Model Analysis             | Pricing page content           |
| `A3`      | Core Messaging & Value Proposition | Homepage hero + CTA copy       |
| `A4`      | Target Audience Identification     | All pages (language signals)   |
| `A5`      | Funnel Strategy Breakdown          | Full site structure + CTAs     |
| `A6`      | SWOT Analysis                      | All modules' outputs combined  |
| `A7`      | Competitive Differentiation Matrix | Cross-competitor comparison    |
| `A8`      | Market Gaps & Opportunities        | A6 + A7 outputs combined       |

**Dependency graph:**
```
A1 ─┐
A2 ─┤
A3 ─┼──► A6 (SWOT) ──┐
A4 ─┤                  ├──► A8 (Market Gaps)
A5 ─┘    A7 (Matrix) ─┘

A1-A5: fully parallel
A6:    depends on A1-A5
A7:    depends on A1-A5 (parallel with A6)
A8:    depends on A6 + A7
```

### Stage 4 — Synthesis Engine

| Module              | Responsibility                                          |
|---------------------|---------------------------------------------------------|
| `section_assembler` | Merge analysis outputs into ordered report structure    |
| `confidence_tagger` | Attach confidence levels to all claims and assumptions  |
| `citation_linker`   | Map claims back to source URLs and page snapshots       |
| `consistency_check` | Verify no contradictions across sections                |

### Stage 5 — Report Renderer

| Module            | Responsibility                                |
|-------------------|-----------------------------------------------|
| `markdown_writer` | Generate final PDF-ready markdown             |
| `pdf_exporter`    | Convert markdown to PDF (via Puppeteer/wkhtmltopdf) |
| `json_exporter`   | Structured JSON output for downstream systems |

---

## 2. Reusable Prompt Blocks

Each prompt block is a self-contained unit. Variables use `{{mustache}}` syntax.

---

### PROMPT BLOCK: System Context (shared across all modules)

```
SYSTEM:
You are a competitive intelligence analyst. You produce structured,
data-backed analysis for executive decision-makers.

Rules:
- No filler language. Every sentence must convey information.
- When making an inference, state it as an inference and assign a
  confidence level: HIGH (direct evidence), MEDIUM (reasonable inference),
  LOW (speculative).
- Use the exact section headers provided.
- Cite specific evidence from the source material using [Source: URL] format.
- If data is insufficient for a section, say so explicitly rather than
  fabricating analysis.

Industry context: {{industry}}
```

---

### PROMPT BLOCK P1: Company Overview

```
USER:
Analyze the following company based on their web presence.

Company: {{company_name}}
Source content:
---
{{homepage_content}}
---
{{about_page_content}}
---

Produce a "Company Overview" section with:
- What the company does (1-2 sentences)
- Business model (SaaS / marketplace / services / hybrid)
- Estimated company stage (startup / growth / enterprise)
- Key differentiator claims (as stated by the company)
- Notable partnerships or integrations mentioned

Format as markdown with H3 subheadings.
```

---

### PROMPT BLOCK P2: Pricing Model Analysis

```
USER:
Analyze the pricing strategy of {{company_name}} based on their pricing page.

Source content:
---
{{pricing_page_content}}
---

Produce a "Pricing Model Analysis" section with:
- Pricing model type (freemium / tiered / usage-based / flat-rate / custom)
- Tier breakdown: name, price, key features, target persona per tier
- Feature gating strategy (what's locked behind upgrades)
- Pricing psychology signals (anchoring, decoy tiers, annual discount %)
- Comparison to typical {{industry}} pricing patterns

If no public pricing exists, note this and analyze what signals suggest
about their pricing approach (e.g., "Contact Sales" = enterprise-focused).

Output as markdown with a comparison table where applicable.
```

---

### PROMPT BLOCK P3: Core Messaging & Value Proposition

```
USER:
Extract and analyze the core messaging of {{company_name}}.

Source content (homepage hero, CTAs, taglines):
---
{{homepage_content}}
---

Produce a "Core Messaging & Value Proposition" section with:
- Primary headline / tagline
- Value proposition (what outcome do they promise?)
- Messaging framework: is it pain-driven, aspiration-driven, or feature-driven?
- Emotional vs rational appeal ratio
- Call-to-action language and urgency signals
- Key phrases repeated across pages (messaging pillars)

Format as markdown.
```

---

### PROMPT BLOCK P4: Target Audience Identification

```
USER:
Identify the target audience of {{company_name}} based on language,
positioning, and content signals.

Source content:
---
{{all_pages_content}}
---

Produce a "Target Audience Identification" section with:
- Primary persona (role, seniority, company size)
- Secondary persona(s) if evident
- Language complexity level (technical vs accessible)
- Industry vertical signals
- Evidence supporting each identification [cite specific copy]

Format as markdown.
```

---

### PROMPT BLOCK P5: Funnel Strategy Breakdown

```
USER:
Analyze the marketing/sales funnel strategy of {{company_name}}.

Source content:
---
{{full_site_content}}
---

Produce a "Funnel Strategy Breakdown" section with:
- Awareness: content marketing, SEO signals, social proof placement
- Consideration: comparison pages, case studies, demo/trial offers
- Conversion: CTA strategy, friction reducers (free trial, money-back, etc.)
- Retention signals: community, education, onboarding content
- Primary conversion mechanism (PLG / sales-led / hybrid)

Format as markdown.
```

---

### PROMPT BLOCK P6: SWOT Analysis

```
USER:
Based on the following pre-analyzed data for {{company_name}}, produce
a SWOT analysis.

Company Overview: {{A1_output}}
Pricing Analysis: {{A2_output}}
Messaging Analysis: {{A3_output}}
Target Audience: {{A4_output}}
Funnel Strategy: {{A5_output}}

Produce a "SWOT Analysis" section as a 2x2 markdown table with
3-5 bullet points per quadrant. Each bullet must reference specific
evidence from the analysis above.

Mark each point with confidence: [HIGH], [MEDIUM], or [LOW].
```

---

### PROMPT BLOCK P7: Competitive Differentiation Matrix

```
USER:
Compare the following competitors across key dimensions.

{{#each competitors}}
## {{company_name}}
{{A1_output}}
{{A2_output}}
{{A3_output}}
{{/each}}

Produce a "Competitive Differentiation Matrix" as a markdown table with:
- Rows: Pricing Model, Target Audience, Primary Value Prop, Key Feature,
  Conversion Strategy, Content Maturity, Brand Positioning
- Columns: one per competitor
- Cell values: concise (5-10 words max)

Below the table, write 2-3 sentences on the most significant
differentiators.
```

---

### PROMPT BLOCK P8: Market Gaps & Strategic Opportunities

```
USER:
Based on the SWOT analyses and differentiation matrix, identify market
gaps and strategic opportunities.

SWOT Analyses: {{A6_output}}
Differentiation Matrix: {{A7_output}}
Industry: {{industry}}

Produce a "Market Gaps & Strategic Opportunities" section with:
- 3-5 underserved needs or unaddressed segments
- For each gap: description, evidence, opportunity size estimate
  (HIGH/MEDIUM/LOW), and recommended action
- Rank opportunities by impact vs effort

Format as markdown with a summary table.
```

---

## 3. System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        API Gateway                          │
│                    POST /reports/generate                    │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    Orchestrator Service                      │
│              (manages pipeline execution)                    │
│                                                             │
│  ┌─────────┐   ┌──────────┐   ┌──────────┐   ┌─────────┐  │
│  │  Queue   │──►│ Stage    │──►│ Dependency│──►│ State   │  │
│  │ Manager  │   │ Runner   │   │ Resolver  │   │ Store   │  │
│  └─────────┘   └──────────┘   └──────────┘   └─────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   Scraping   │ │   Analysis   │ │   Rendering  │
│   Workers    │ │   Workers    │ │   Workers    │
│              │ │              │ │              │
│ - Playwright │ │ - LLM calls  │ │ - MD output  │
│ - Caching    │ │ - Prompt mgr │ │ - PDF export │
│ - Rate limit │ │ - Retry/fallb│ │ - JSON export│
└──────┬───────┘ └──────┬───────┘ └──────┬───────┘
       │                │                │
       ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────┐
│                     Data Layer                               │
│                                                             │
│  ┌──────────┐  ┌──────────────┐  ┌────────────────────┐    │
│  │  Cache    │  │  Report Store │  │  Prompt Template   │    │
│  │ (Redis)   │  │  (Postgres)   │  │  Registry (files)  │    │
│  └──────────┘  └──────────────┘  └────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### Tech Stack Recommendation

| Layer            | Technology                  | Rationale                          |
|------------------|-----------------------------|------------------------------------|
| API              | FastAPI (Python)            | Async-native, typed, fast          |
| Orchestration    | Celery + Redis              | Task queue with dependency chains  |
| Scraping         | Playwright                  | JS-rendered pages, reliable        |
| LLM Integration  | Anthropic Python SDK        | Claude for all analysis prompts    |
| Caching          | Redis                       | Scrape cache + intermediate results|
| Storage          | PostgreSQL                  | Report storage, audit trail        |
| PDF Generation   | WeasyPrint or Puppeteer     | Markdown-to-PDF with styling       |
| Prompt Mgmt      | File-based Jinja2 templates | Version-controlled, testable       |

### API Contract

```
POST /reports/generate
{
  "company_name": "Acme Corp",
  "industry": "B2B SaaS — project management",
  "competitor_urls": [
    "https://competitor1.com",
    "https://competitor2.com",
    "https://competitor3.com"
  ],
  "options": {
    "sections": ["all"],       // or pick specific: ["pricing", "swot"]
    "output_format": "markdown" // "markdown" | "pdf" | "json"
  }
}

Response:
{
  "report_id": "uuid",
  "status": "processing",
  "estimated_steps": 12,
  "poll_url": "/reports/uuid/status"
}
```

### File Structure

```
competitive-intel-engine/
├── api/
│   ├── main.py                  # FastAPI app, routes
│   └── schemas.py               # Pydantic request/response models
├── orchestrator/
│   ├── pipeline.py              # Stage sequencing + dependency graph
│   ├── tasks.py                 # Celery task definitions
│   └── state.py                 # Report state management
├── scraping/
│   ├── fetcher.py               # URL fetching with Playwright
│   ├── crawler.py               # Sitemap/page discovery
│   ├── parser.py                # HTML → markdown conversion
│   └── cache.py                 # Scrape result caching
├── analysis/
│   ├── base.py                  # Base analysis module interface
│   ├── company_overview.py      # A1
│   ├── pricing.py               # A2
│   ├── messaging.py             # A3
│   ├── audience.py              # A4
│   ├── funnel.py                # A5
│   ├── swot.py                  # A6
│   ├── differentiation.py       # A7
│   └── market_gaps.py           # A8
├── prompts/
│   ├── system.jinja2            # Shared system prompt
│   ├── p1_overview.jinja2       # Through P8
│   ├── ...
│   └── p8_market_gaps.jinja2
├── rendering/
│   ├── markdown.py              # Assemble final markdown
│   ├── pdf.py                   # Markdown → PDF
│   └── templates/
│       └── report.css           # PDF styling
├── config/
│   └── settings.py              # Environment config
├── tests/
│   ├── test_prompts/            # Golden-file tests for prompt outputs
│   ├── test_scraping/
│   └── test_analysis/
└── requirements.txt
```

### Execution Timeline (typical run)

```
t=0s    ── Receive request
t=1s    ── Stage 1: Begin scraping 3 competitors (parallel)
t=8s    ── Stage 2: Normalize all scraped content
t=10s   ── Stage 3: Run A1-A5 in parallel (5 LLM calls × 3 competitors)
t=30s   ── Stage 3: Run A6 + A7 (depends on A1-A5)
t=40s   ── Stage 3: Run A8 (depends on A6 + A7)
t=42s   ── Stage 4: Synthesis + confidence tagging
t=45s   ── Stage 5: Render markdown / PDF
t=46s   ── Return completed report
```

### Cost Estimate Per Report

| Component               | Calls | Est. Tokens    | Est. Cost  |
|--------------------------|-------|----------------|------------|
| A1-A5 (×3 competitors)  | 15    | ~60k in, ~15k out | ~$1.50  |
| A6 SWOT (×3)            | 3     | ~20k in, ~3k out  | ~$0.40  |
| A7 Matrix                | 1     | ~15k in, ~2k out  | ~$0.30  |
| A8 Gaps                  | 1     | ~10k in, ~2k out  | ~$0.20  |
| Synthesis pass           | 1     | ~20k in, ~5k out  | ~$0.40  |
| **Total**                | **21**| **~125k in, ~27k out** | **~$2.80** |

*Estimates based on Claude Sonnet 4.5 pricing. Scale down with Haiku for drafts.*

---

## Key Design Decisions

1. **Prompt templates are files, not code** — version-controlled, A/B testable, swappable without deploys.
2. **Analysis modules are stateless functions** — input data in, markdown section out. No side effects.
3. **Dependency graph is explicit** — A6/A7/A8 wait for upstream. Everything else runs in parallel.
4. **Confidence tagging is mandatory** — every claim is tagged HIGH/MEDIUM/LOW so executives know what's solid vs. speculative.
5. **Scrape caching is aggressive** — same URL within 24h returns cached content. Avoids rate limits and reduces latency.
6. **Each section is independently re-runnable** — if A3 output is weak, re-run just that module without restarting the pipeline.
