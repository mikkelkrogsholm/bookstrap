# Web Search Strategies

This document outlines effective web search strategies for the research skill, including query formulation, provider selection, and result evaluation.

## Search Strategies by Source Type

### Academic Papers
- **Query formulation**: Include author names, publication years, specific terminology
- **Domain filtering**: `allowed_domains: ["scholar.google.com", "jstor.org", "pubmed.ncbi.nlm.nih.gov", "arxiv.org", "researchgate.net"]`
- **Keywords**: "study", "research", "analysis", "methodology", "peer-reviewed"
- **Date filtering**: Prefer recent publications unless historical context needed

### Primary Documents
- **Query formulation**: Include document type, historical period, issuing authority
- **Domain filtering**: `allowed_domains: ["archive.org", "*.gov", "*.edu", "loc.gov"]`
- **Keywords**: "original", "manuscript", "archive", "primary source", "historical document"
- **Search refinement**: Include specific dates, locations, or institutional sources

### News Articles
- **Query formulation**: Include event name, date range, location, key participants
- **Domain filtering**: Reputable news sources (NYTimes, Reuters, AP, BBC, WSJ)
- **Keywords**: "breaking news", "report", "investigation", "exclusive"
- **Date filtering**: Essential for current events, use date range queries

### General Web Content
- **Query formulation**: Natural language queries, specific phrases in quotes
- **Domain filtering**: Block low-quality domains (content farms, scrapers)
- **Keywords**: Vary based on topic
- **Evaluation**: Cross-reference multiple sources

## Query Formulation Techniques

### Keyword Selection
1. **Start broad, refine narrow**: Begin with general terms, add specifics
2. **Use synonyms**: Try alternative terms for the same concept
3. **Include context**: Add genre, time period, or category identifiers
4. **Avoid stop words**: Unless part of a quoted phrase, minimize "the", "a", "an"

### Boolean Operators (Provider-Dependent)
- **AND**: Implicit in most search engines (space-separated terms)
- **OR**: Alternative terms (use explicitly when supported)
- **NOT/Minus**: Exclude terms (`-excluded_term`)
- **Quotes**: Exact phrase matching (`"exact phrase"`)
- **Site-specific**: `site:domain.com search terms`

### Advanced Query Patterns
- **Quoted phrases**: `"specific phrase here"` for exact matching
- **Wildcard searches**: `author * book title` (if supported)
- **Date ranges**: `topic 2020..2024` or use provider date filters
- **File type**: `filetype:pdf research topic` (if supported)

### Query Refinement Workflow
1. **Initial broad query**: Get overview of available information
2. **Analyze top results**: Identify common themes, terminology
3. **Refine with specific terms**: Add discovered keywords
4. **Filter by date/domain**: Narrow to authoritative sources
5. **Cross-reference**: Verify information across multiple results

## Search Provider Comparison

### Tavily
- **Strengths**: AI-optimized results, content extraction, research-focused
- **Best for**: Comprehensive research, fact-finding, current events
- **Rate limiting**: Check API documentation for limits
- **Query features**: Natural language, semantic search
- **Result format**: Structured content with relevance scores

### Brave Search
- **Strengths**: Privacy-focused, independent index, no tracking
- **Best for**: General web search, privacy-sensitive queries
- **Rate limiting**: API tier-dependent
- **Query features**: Standard boolean, date filters
- **Result format**: Traditional search results with snippets

### Serper (Google Search API)
- **Strengths**: Google's index via API, comprehensive coverage
- **Best for**: Broad coverage, established ranking algorithms
- **Rate limiting**: API credits-based pricing
- **Query features**: Full Google search syntax support
- **Result format**: JSON with rankings, snippets, metadata

### Google Custom Search
- **Strengths**: Direct Google access, customizable
- **Best for**: High-volume searches, specific domain sets
- **Rate limiting**: Free tier limited, paid tier higher
- **Query features**: Full Google syntax, advanced operators
- **Result format**: Structured JSON with rich metadata

### Provider Selection Guidelines
1. **Academic research**: Tavily (AI-optimized) or Google Scholar-specific searches
2. **Privacy-critical**: Brave Search
3. **Comprehensive coverage**: Serper/Google
4. **Fact-checking**: Tavily or cross-provider validation
5. **Current events**: Tavily or Google with date filters

## Domain Filtering Patterns

### Allowed Domains (High-Quality Sources)
```javascript
// Academic
["*.edu", "scholar.google.com", "jstor.org", "arxiv.org", "pubmed.ncbi.nlm.nih.gov"]

// Government
["*.gov", "*.mil", "europa.eu", "un.org"]

// News (Reputable)
["nytimes.com", "reuters.com", "apnews.com", "bbc.com", "wsj.com", "theguardian.com"]

// Reference
["wikipedia.org", "britannica.com", "archive.org"]

// Technical Documentation
["github.com", "stackoverflow.com", "docs.microsoft.com", "developer.mozilla.org"]
```

### Blocked Domains (Low-Quality Sources)
```javascript
// Content farms
["*.blogspot.com", "medium.com/random-user", "hubpages.com"]

// Scrapers/aggregators
["answers.com", "ask.com"]

// Unreliable
// Domain-specific blocking based on known low-quality sources
```

### Domain Filtering Implementation
```javascript
// WebSearch tool usage
WebSearch({
  query: "climate change impact 2024",
  allowed_domains: ["*.edu", "*.gov", "nature.com", "science.org"],
  blocked_domains: ["contentfarm.com", "lowquality.net"]
})
```

## Result Evaluation Criteria

### Relevance Scoring
1. **Title match**: Does title contain key query terms?
2. **Snippet relevance**: Does description match search intent?
3. **Domain authority**: Is source reputable for this topic?
4. **Publication date**: Is information current/relevant to time period?
5. **Content depth**: Snippet suggests comprehensive vs. superficial coverage

### Quality Indicators
- **Author credentials**: Expert in field, institutional affiliation
- **Citations**: References to primary sources, peer review
- **Domain reputation**: Known authority in subject area
- **Content freshness**: Recent publication or updated content
- **Writing quality**: Clear, professional, well-structured

### Red Flags (Low-Quality)
- **Clickbait titles**: Sensational, misleading headlines
- **Ad-heavy pages**: Excessive advertising, pop-ups
- **Thin content**: Short, superficial coverage
- **No attribution**: Missing author, sources, or citations
- **Extremist bias**: Highly polarized, non-factual claims

### Cross-Validation Process
1. **Multiple sources**: Verify claims across 3+ independent sources
2. **Source diversity**: Mix academic, news, government sources
3. **Fact-checking**: Check against known fact-checking sites
4. **Date verification**: Ensure information is current
5. **Bias assessment**: Consider political/commercial bias

## Rate Limiting Considerations

### API Rate Limits
- **Tavily**: Check current plan limits (e.g., 1000 requests/month free tier)
- **Brave**: Tier-dependent (e.g., 2000 requests/month)
- **Serper**: Credit-based pricing (e.g., $50 = 1000 searches)
- **Google Custom Search**: 100/day free, paid tiers available

### Rate Limiting Strategies
1. **Batch queries**: Combine related searches when possible
2. **Cache results**: Store search results to avoid re-querying
3. **Query optimization**: Make queries specific to reduce iterations
4. **Provider rotation**: Switch providers if one hits limits
5. **Exponential backoff**: Retry with increasing delays on errors

### Error Handling
```javascript
// Pseudo-code for rate limit handling
try {
  results = await webSearch(query);
} catch (RateLimitError) {
  // Wait and retry or switch provider
  await sleep(60000); // Wait 1 minute
  results = await webSearch(query, { provider: 'alternative' });
}
```

## Search Workflow Best Practices

### Pre-Search Planning
1. **Define objectives**: What specific information is needed?
2. **Identify source types**: Academic, news, primary documents?
3. **Select providers**: Match provider to objective
4. **Prepare queries**: Formulate 2-3 query variations

### During Search
1. **Start broad**: Initial exploratory query
2. **Analyze top results**: What terminology appears frequently?
3. **Refine iteratively**: Add discovered terms, filter domains
4. **Track sources**: Note URLs, publication dates, authors
5. **Assess quality**: Apply evaluation criteria continuously

### Post-Search Processing
1. **Organize results**: Group by theme, source type, quality
2. **Extract key information**: Create structured notes
3. **Cross-reference**: Verify claims across sources
4. **Document sources**: Maintain full citation information
5. **Identify gaps**: Note missing information for follow-up

## Example Search Patterns

### Historical Research
```javascript
// Broad initial query
"American Civil War 1863 Gettysburg"

// Refined with domain filtering
allowed_domains: ["*.edu", "*.gov", "loc.gov", "archive.org"]

// Further refined with specific sources
"Gettysburg Address primary source transcript"
```

### Academic Research
```javascript
// Initial query
"machine learning natural language processing 2023"

// Refined for academic sources
allowed_domains: ["scholar.google.com", "arxiv.org", "*.edu"]

// Specific paper search
"transformer architecture attention mechanism 2023 site:arxiv.org"
```

### Current Events
```javascript
// Breaking news
"climate summit 2024 outcomes"
blocked_domains: ["contentfarm.com", "unreliable.net"]

// Date-filtered
"climate summit 2024" + date_filter: last_week
allowed_domains: ["reuters.com", "apnews.com", "bbc.com"]
```

### Fact-Checking
```javascript
// Multi-source validation
query: "specific claim to verify"
allowed_domains: [
  "factcheck.org",
  "snopes.com",
  "politifact.com",
  "reuters.com/fact-check"
]
```
