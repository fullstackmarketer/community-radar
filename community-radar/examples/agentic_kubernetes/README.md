# Example: Agentic + Kubernetes Content Campaign

## Campaign Overview
- **Topic:** Agentic AI workloads on Kubernetes/EKS
- **Platforms scraped:** Reddit (258 threads), Hacker News (1,102 stories), Dev.to (145 articles)
- **Date range:** August 2024 – August 2026
- **Collection time:** ~45 minutes total across all platforms

## Key Findings

### Volume & Growth
| Platform | Threads | YoY Growth |
|----------|---------|------------|
| Reddit | 258 | +49% |
| Hacker News | 1,102 | +815% |
| Dev.to | 145 | N/A (first run) |

### Top Theme: Security is the #1 Gating Concern
- RBAC mentions on Reddit: +1,500% YoY
- Security threads: 94 on Reddit alone
- Top Dev.to article: "Agent Sandboxes: Giving AI Agents Their Own Little Linux Box" (32❤️)
- Community consensus: "We want to deploy agents to K8s but don't know how to do it safely"

### Platform-Specific Insights
- **Reddit:** Discussion-driven. Debates about production readiness, job displacement, tool comparisons
- **Hacker News:** Builder-driven. Open-source tool launches dominate. "Show HN" = 75% of high-performing content
- **Dev.to:** Tutorial-driven. Clear gap in EKS-specific agent deployment guides

## Content Strategy Output

### Tier 1 — Category-Defining (Education)
1. What is Agentic AI on Kubernetes?
2. AI SRE: Hype vs. Reality
3. The Security Problem: AI Agents + Production Clusters
4. Patterns for Multi-Agent Systems on K8s
5. MCP + Kubernetes: The Emerging Standard
6. The Automation Anxiety

### Tier 2 — Product-Focused (EKS)
1. Running AI Agents on EKS: Complete Guide
2. Agent Identity & RBAC on EKS
3. Cost-Optimizing Agentic Workloads on EKS
4. Building an AI SRE Agent for EKS
5. LangGraph Agents on EKS
6. GPU Inference at Scale on EKS

## How to Reproduce
```bash
cd collectors/

# 1. Reddit
# Edit SEARCH_TERMS in reddit_collector.py, then:
python3 reddit_collector.py

# 2. Hacker News
python3 hackernews_collector.py

# 3. Dev.to
python3 devto_collector.py
```
