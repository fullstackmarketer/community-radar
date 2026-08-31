# 🧠 Community Radar Methodology

## The 5-Step Content Intelligence Framework

A data-driven approach to content strategy that replaces guesswork with real community signals.

---

## Step 1: Define Your Campaign Theme

Before collecting data, define:
- **Topic territory** — What content category are you trying to own?
- **Two-tier structure** — Category-defining (educational) vs. product-focused (your solution)
- **Target audience** — Practitioners, decision-makers, or builders?

**Example:** For an "Agentic AI on Kubernetes" campaign:
- Tier 1 (Education): "What is agentic AI on K8s, and why does it matter?"
- Tier 2 (Product): "Running AI agents on EKS: the complete guide"

---

## Step 2: Choose Search Terms

Generate 3-6 keyword variations that cover your topic:

```
Primary term:     "agentic kubernetes"
Abbreviation:     "agentic k8s"
Long-tail:        "AI agents kubernetes"
Branded:          "agentic EKS"
Conversational:   "agents on kubernetes"
```

**Tips:**
- Use the platform's search syntax (Reddit/Arctic Shift: `Word1 Word2` = AND)
- Include abbreviations your audience uses (k8s, EKS, etc.)
- Start broad, then narrow based on initial results

---

## Step 3: Collect Multi-Platform Data

Each platform serves a different purpose in your intelligence:

| Platform | What It Tells You | Signal Type |
|----------|-------------------|-------------|
| **Reddit** | What practitioners are debating, questioning, struggling with | Pain points, opinions, "should we?" |
| **Hacker News** | What builders are creating and launching | Tools, demos, "look what I built" |
| **Dev.to** | What tutorials exist and what gaps remain | How-to content, tutorial opportunities |
| **Bluesky** | Real-time pulse from thought leaders | Emerging narratives, hot takes |

**Pro tip:** Run all collectors on the same keywords to get a cross-platform view. The *same topic* gets discussed very differently on each platform.

---

## Step 4: Analyze for Themes

### 4a. Quantitative Analysis
- **Volume trends** — monthly post counts, year-over-year growth
- **Engagement distribution** — which topics get the most upvotes/comments
- **Platform comparison** — where is the conversation biggest?
- **Term performance** — which keyword variations surface the most content?

### 4b. Theme Extraction
Categorize threads into themes using keyword signals:
- **Security / RBAC / Sandboxing** — the gatekeeping concern
- **Cost / Scaling** — the practical constraint
- **Agent Frameworks** — the tooling layer
- **AI SRE / Ops Automation** — the emerging use case
- **Self-hosting / Homelab** — the DIY community

### 4c. Pain Point Identification
Sort by comment count (not upvotes). The most-discussed threads reveal:
- What people are **stuck on**
- What has **no consensus answer** yet
- Where the **content gap** is widest

### 4d. Year-over-Year Signal Tracking
Track keyword frequency shifts between years to identify:
- **Rising signals** — topics gaining momentum (invest here)
- **Declining signals** — topics losing interest (avoid)
- **New signals** — topics that didn't exist last year (first-mover opportunity)

---

## Step 5: Map to Content Strategy

### Two-Tier Content Mapping

**Tier 1 — Category-Defining (Education)**
- Maps to the **top pain points** and **unanswered questions**
- Format: blog posts, whitepapers, thought leadership
- Platform: Reddit, LinkedIn, conferences
- Goal: Establish authority, earn trust

**Tier 2 — Product-Focused (Your Solution)**
- Maps to the **specific problems your product solves**
- Format: tutorials, demos, reference architectures, open-source tools
- Platform: HN ("Show HN"), Dev.to, GitHub
- Goal: Drive adoption, show differentiation

### Prioritization Matrix

Score each content idea on:
1. **Engagement signal strength** — how many threads, how much engagement?
2. **Content gap** — is anyone already covering this well?
3. **Product alignment** — does your product have a story here?
4. **Urgency** — is this trending up or stable?

### Platform-Specific Formatting

| Platform | What Works | What Doesn't |
|----------|-----------|--------------|
| **Reddit** | Honest opinions, "we tried X and here's what happened" | Marketing-speak, self-promotion |
| **HN** | Open-source tools, "Show HN" with GitHub links, benchmarks | Thought leadership without code, listicles |
| **Dev.to** | Step-by-step tutorials, "how I built X" | Short opinion pieces, news roundups |
| **LinkedIn** | Methodology posts, data-backed insights, career narratives | Generic hot takes without evidence |

---

## The Feedback Loop

This isn't a one-time exercise. Re-run the collectors monthly to:
1. Track whether your content moved the needle (are people citing you?)
2. Spot emerging themes before competitors
3. Update your content calendar based on fresh data

---

## Example Output

Using this methodology on "Agentic AI + Kubernetes" (Aug 2024–2026):

| Source | Threads | Key Insight |
|--------|---------|-------------|
| Reddit | 258 | Security is THE gating concern (RBAC +1500% YoY) |
| HN | 1,102 | Builders want open-source tools, not blog posts |
| Dev.to | 145 | Tutorial gap on agent sandboxing and EKS deployment |

This led to a 12-piece content strategy with clear prioritization, grounded in what the community is actually asking for — not what we assumed they wanted.

---

*Community Radar — by [Sabari Vasudeo Sawant](https://github.com/sabsawan)*
*Apache 2.0 Licensed*
