# Source Reliability Evaluation Framework

Comprehensive framework for evaluating and scoring source reliability across academic, journalistic, and web sources. Use this to assign reliability tiers before ingestion.

---

## Reliability Tier System

### Tier 1: High Reliability (8-10 points)

**Definition**: Authoritative, peer-reviewed, or primary sources with strong evidence and expert authorship.

**Examples**:
- Peer-reviewed academic journals
- Government archives and official documents
- Primary sources (letters, diaries, official records, original data)
- Monographs from university presses
- Expert-authored books from reputable publishers
- Established historical archives (National Archives, Imperial War Museum, etc.)

**Usage Guidelines**:
- Can be cited as sole source for factual claims
- High confidence in accuracy
- Use for critical plot points, key facts, thesis support

**Minimum Requirements**:
- Clear authorship with verifiable expertise
- Rigorous review process OR primary source provenance
- Citations and references to support claims
- Published by reputable institution

---

### Tier 2: Medium Reliability (5-7 points)

**Definition**: Professional journalism, well-researched secondary sources, reputable publications without peer review.

**Examples**:
- Major newspapers (NYT, Guardian, Washington Post)
- Established magazines (The Atlantic, The New Yorker)
- Well-sourced nonfiction books from mainstream publishers
- Institutional reports from NGOs, think tanks
- Documentary films from reputable producers
- Museum exhibition materials
- Trade publications with editorial standards

**Usage Guidelines**:
- Prefer 2+ sources for key claims
- Good for context and narrative color
- Cross-verify important facts against Tier 1 sources
- Acceptable as primary source for recent events lacking academic coverage

**Minimum Requirements**:
- Professional editorial oversight
- Named author or credible organization
- Evidence of fact-checking
- Citations or source attribution

---

### Tier 3: Low Reliability (2-4 points)

**Definition**: General reference sources, crowdsourced content, unverified but useful leads.

**Examples**:
- Wikipedia
- General encyclopedias (Britannica online)
- Aggregator sites (news aggregators, content farms)
- Self-published books without peer review
- Personal websites of experts (not peer-reviewed)
- Fan wikis and specialized community databases

**Usage Guidelines**:
- Use as research leads only
- Never cite as primary source
- Verify all facts via Tier 1 or Tier 2 sources
- Useful for discovering keywords, related topics, bibliographies

**Minimum Requirements**:
- Transparent about sources (even if not verified)
- Updated within reasonable timeframe
- No obvious commercial or ideological bias

---

### Tier 4: Very Low Reliability (0-1 points)

**Definition**: Personal opinion, promotional content, uncredited sources, questionable provenance.

**Examples**:
- Random blogs without credentials
- Social media posts
- Forums and comment sections
- Promotional or marketing content
- Sites without author attribution
- Content with clear ideological or commercial bias

**Usage Guidelines**:
- Avoid for factual claims
- May be useful for cultural context (e.g., period slang, popular perception)
- Never ingest without flagging as unreliable
- Consider only if no higher-tier sources exist

**Minimum Requirements**:
- Only use if topic is impossible to source otherwise
- Flag prominently in database
- Consider as "color" not fact

---

## Reliability Scoring Rubric

Evaluate each source on four dimensions. Add points to determine tier.

### 1. Authority (0-3 points)

**3 points**:
- Author is recognized expert in field (PhD, professional credentials)
- Published by prestigious institution (Oxford University Press, Cambridge, etc.)
- Peer-reviewed by domain experts

**2 points**:
- Author has relevant experience or credentials
- Published by reputable publisher or established media organization
- Editorial review process

**1 point**:
- Author has some relevant background
- Published by legitimate but less prestigious outlet
- Basic editorial oversight

**0 points**:
- Anonymous or uncredited author
- Self-published or unknown publisher
- No editorial oversight

**How to evaluate**:
- Check "About" page or author bio
- Look up author credentials (LinkedIn, institutional profiles)
- Research publisher reputation
- Check if publication has peer-review policy

---

### 2. Evidence Quality (0-3 points)

**3 points**:
- Extensive citations to primary sources
- Detailed bibliography or references section
- Quotes original documents, data, or eyewitness accounts
- Transparent methodology

**2 points**:
- Cites credible secondary sources
- Includes some references or footnotes
- Provides specific details and examples
- Acknowledges sources

**1 point**:
- General references without specifics
- Some evidence but limited depth
- Few citations or vague attribution

**0 points**:
- No citations or references
- Unsupported assertions
- Anecdotal evidence only
- Vague or unverifiable claims

**How to evaluate**:
- Count footnotes/endnotes
- Check if references are specific (page numbers, dates)
- Verify if cited sources are credible
- Look for primary source quotes

---

### 3. Recency and Currency (0-2 points)

**2 points**:
- Published recently within topic's relevant timeframe
- Updated or revised if topic has evolved
- Author confirms information is still current

**1 point**:
- Published within reasonable timeframe
- No major developments since publication
- Not updated but still relevant

**0 points**:
- Outdated for topic area
- Superseded by newer research
- No indication of currency

**How to evaluate**:
- Check publication date
- Research if newer scholarship contradicts claims
- Consider field evolution (WWII history vs. tech topics)
- Look for revision dates or "last updated" timestamps

**Note**: Recency is relative to topic
- Historical topics: Sources from 1990s+ generally acceptable
- Scientific topics: Prefer last 5-10 years
- Current events: Prefer last 1-2 years

---

### 4. Objectivity and Bias (0-2 points)

**2 points**:
- Acknowledges limitations and uncertainties
- Presents multiple perspectives or counter-arguments
- No obvious commercial, political, or ideological agenda
- Discloses conflicts of interest

**1 point**:
- Generally balanced but some bias detectable
- Acknowledges other views briefly
- Minor commercial or ideological lean
- Transparent about perspective

**0 points**:
- Heavily biased or one-sided
- Promotional or advocacy-focused
- No acknowledgment of limitations
- Conceals conflicts of interest

**How to evaluate**:
- Check for "About" or disclosure statements
- Look for balanced language vs. emotional/loaded terms
- See if counterarguments are addressed
- Research organization's mission and funding

---

## Scoring Examples

### Example 1: Peer-Reviewed Journal Article

**Source**: "Wireless Operator Training in the Special Operations Executive, 1941-1944" by Dr. Sarah Thompson, _Journal of Military History_, Vol. 84, No. 2 (2020)

**Evaluation**:
- **Authority**: 3 pts (PhD historian, peer-reviewed journal, university press)
- **Evidence**: 3 pts (50+ footnotes, cites National Archives, primary documents)
- **Recency**: 2 pts (2020, recent scholarship, still current)
- **Objectivity**: 2 pts (balanced, acknowledges gaps, no bias)

**Total**: 10/10 → **High Reliability**

---

### Example 2: Mainstream Newspaper Article

**Source**: "The Secret Lives of SOE Agents in Lyon" by Jane Doe, _The Guardian_, March 15, 2019

**Evaluation**:
- **Authority**: 2 pts (professional journalist, reputable newspaper)
- **Evidence**: 2 pts (cites historians, references books, some primary sources)
- **Recency**: 2 pts (2019, recent)
- **Objectivity**: 1 pt (balanced but some narrative flair, minor editorial bias)

**Total**: 7/10 → **Medium Reliability**

---

### Example 3: Wikipedia Article

**Source**: "Special Operations Executive" on Wikipedia

**Evaluation**:
- **Authority**: 0 pts (crowdsourced, no single author)
- **Evidence**: 2 pts (extensive citations, references good sources)
- **Recency**: 1 pt (regularly updated but no version control assurance)
- **Objectivity**: 1 pt (attempts balance but subject to vandalism/bias)

**Total**: 4/10 → **Low Reliability**

---

### Example 4: Personal Blog

**Source**: "My Grandfather's WWII Stories" on personalhistoryblog.com

**Evaluation**:
- **Authority**: 0 pts (no credentials, personal blog)
- **Evidence**: 0 pts (anecdotal, no citations)
- **Recency**: 1 pt (recent post)
- **Objectivity**: 0 pts (personal perspective, family bias)

**Total**: 1/10 → **Very Low Reliability**

---

## Source Type Guidelines

### Academic Sources

**Preferred characteristics**:
- Peer-reviewed journals (History, Literature, Science)
- University press monographs
- Scholarly book chapters
- Conference proceedings from academic societies
- Doctoral dissertations

**Red flags**:
- Predatory journals (pay-to-publish with no review)
- Vanity presses masquerading as academic
- No peer review process
- Author has no institutional affiliation

**Where to find**:
- Google Scholar
- JSTOR
- PubMed (sciences)
- Project MUSE (humanities)
- University library databases

**Typical reliability**: High (8-10 points)

---

### Journalism Sources

**Preferred characteristics**:
- Established newspapers/magazines with editorial standards
- Investigative journalism with named sources
- Fact-checking and corrections policies
- Bylines with author credentials

**Tier 1 Journalism** (7-8 points):
- New York Times, Washington Post, The Guardian, The Atlantic
- Reuters, Associated Press (wire services)
- BBC News, NPR
- The Economist, Foreign Affairs

**Tier 2 Journalism** (5-6 points):
- Regional newspapers (Boston Globe, LA Times)
- Specialized publications (The Chronicle of Higher Education)
- Reputable international outlets (Le Monde, Der Spiegel)

**Tier 3 Journalism** (3-4 points):
- Tabloids with fact-checking (Daily Mail for context only)
- Opinion sections (clearly marked)
- Aggregator sites (HuffPost, BuzzFeed News)

**Red flags**:
- No corrections policy
- Anonymous authorship
- Clickbait headlines
- Unverified social media as sources

**Typical reliability**: Medium to High (5-8 points)

---

### Web Sources (General)

**Evaluation criteria**:
- **Domain reputation**: .edu, .gov, .org often more credible than .com
- **About page**: Transparent about mission, funding, authorship
- **Contact information**: Legitimate organization provides contact
- **Design and professionalism**: Legitimate sites invest in quality
- **HTTPS**: Secure sites suggest professional operation

**High-quality web sources**:
- Government archives (.gov): National Archives, Library of Congress
- University sites (.edu): Digital humanities projects, research centers
- Museums (.org): Smithsonian, Imperial War Museum
- Professional organizations: IEEE, APA, disciplinary societies

**Medium-quality web sources**:
- Nonprofit organizations with clear mission
- Industry publications with editorial standards
- Expert personal sites (if credentials verifiable)

**Low-quality web sources**:
- Content farms (eHow, Answers.com)
- Sites without clear authorship
- Heavy advertising or affiliate links
- Poor grammar and spelling

**Very low-quality web sources**:
- Anonymous sites
- Conspiracy theory sites
- Sites selling products related to content
- No contact information or transparency

**Typical reliability**: Varies widely (0-10 points, evaluate individually)

---

## Domain Reputation Patterns

Use these heuristics as starting points (still evaluate individually):

### High Reputation Domains
- `.gov` (government): Usually high reliability (7-10 points)
  - nationalarchives.gov.uk, archives.gov, loc.gov
- `.edu` (education): Usually high-medium (6-9 points)
  - University digital collections, faculty pages
  - **Exception**: Student pages (.edu/~student) are low reliability

### Medium Reputation Domains
- `.org` (organization): Variable (3-8 points)
  - Museums, nonprofits: usually high-medium
  - Advocacy groups: medium-low (check bias)
- `.ac.uk`, `.edu.au`, etc. (international academic): High (7-10 points)

### Variable Reputation Domains
- `.com` (commercial): Variable (0-9 points)
  - Major media: medium-high (nytimes.com)
  - Personal blogs: low-very low
  - Commercial sites: usually low (bias toward product)
- `.net`, `.info`, `.biz`: Variable (0-6 points, skepticism warranted)

### Suspicious Domains
- `.click`, `.top`, `.xyz`: Often spam or low quality
- Misspellings of known domains: Likely fraudulent
- Excessive hyphens or numbers: Often spam

**Remember**: Domain is a heuristic, not a rule. Always evaluate content.

---

## Cross-Reference Verification

Increase confidence by cross-referencing sources:

### Strong verification
- **Fact appears in 3+ independent high-reliability sources**
  - Independent = different authors, institutions, methodologies
  - Use with confidence, cite all three

### Moderate verification
- **Fact appears in 2 independent sources, at least one high-reliability**
  - Acceptable for most claims
  - Cite both sources

### Weak verification
- **Fact appears in 1 high-reliability source only**
  - Acceptable but less robust
  - Consider seeking additional confirmation

### Unverified
- **Fact appears in only low/very low reliability sources**
  - Do not use for factual claims
  - Flag as "unverified" if context demands inclusion

### Contradictory sources
- **Sources disagree on fact**
  - Note the disagreement in text
  - Present both views with attribution
  - Seek tie-breaking source (highest reliability)
  - If unresolvable, flag as "disputed"

---

## Recency Weighting

Adjust reliability based on topic type and publication date:

### Historical Topics (e.g., WWII history)
- **Recent scholarship (2000+)**: Full reliability score
- **Classic works (1950-1999)**: Full score if still cited
- **Older works (pre-1950)**: May be primary sources themselves
  - Evaluate as primary source if contemporaneous
  - Lower reliability if superseded by newer research

### Scientific Topics
- **Last 5 years**: Full reliability score
- **5-10 years ago**: Verify if findings replicated/confirmed
- **10+ years ago**: Check if superseded by newer studies
- **Exception**: Seminal papers remain valid even if old

### Current Events
- **Last 1-2 years**: Full reliability score
- **2-5 years ago**: Acceptable if no major developments since
- **5+ years ago**: May be outdated, verify currency

### Timeless Topics (e.g., philosophy, mathematics)
- Age less critical
- Focus on authority and evidence quality

---

## Authority Indicators

How to verify author/publication authority:

### For Individual Authors
- **Academic credentials**: PhD, institutional affiliation, published research
- **Professional experience**: Years in field, recognized positions
- **Citations**: How often cited by other experts (Google Scholar)
- **Awards and honors**: Pulitzer, Nobel, disciplinary awards
- **Peer recognition**: Invited talks, editorships, committee memberships

**Where to check**:
- University faculty pages
- Google Scholar profiles
- LinkedIn professional profiles
- Author's personal/institutional website

### For Publications
- **Impact factor**: For journals (higher = more cited)
- **Publisher reputation**: University presses, established media companies
- **Editorial board**: Recognized experts on board
- **Longevity**: Established publications over new/unknown outlets
- **Peer review**: Explicit peer review process

**Where to check**:
- Journal website ("About" section)
- Publisher website
- Library guides (librarians rate sources)
- Wikipedia (as starting point for publication info)

### For Organizations
- **Mission and funding**: Transparent, aligned with credible goals
- **Leadership**: Credentialed experts in governance
- **Affiliations**: Partnerships with universities, government agencies
- **Track record**: History of accurate, unbiased reporting

**Where to check**:
- Organization's "About" page
- IRS Form 990 (for nonprofits)
- Media Bias/Fact Check (mediabiasfactcheck.com)
- Charity Navigator (for nonprofits)

---

## Automated Reliability Scoring Prompts

Use these LLM prompts to assist with reliability scoring:

### Prompt 1: Initial Source Evaluation

```
Evaluate the reliability of this source for historical/nonfiction research:

URL: [URL]
Title: [Title]
Author: [Author or "Unknown"]
Publication: [Publication name]
Date: [Publication date]

Score the source on these criteria (0-3 points for Authority/Evidence, 0-2 for Recency/Objectivity):

1. AUTHORITY: Author credentials, publisher reputation, peer review
2. EVIDENCE: Citations, references, primary sources, methodology
3. RECENCY: Publication date, updates, currency for topic
4. OBJECTIVITY: Bias, conflicts of interest, balance, limitations acknowledged

Provide:
- Score for each criterion with justification
- Total score (0-10)
- Reliability tier (High 8-10, Medium 5-7, Low 2-4, Very Low 0-1)
- Red flags if any
- Recommendation (ingest, verify first, skip)
```

### Prompt 2: Cross-Reference Check

```
I have these sources making the same factual claim:

Source 1: [Title, author, reliability score]
Source 2: [Title, author, reliability score]
Source 3: [Title, author, reliability score]

Claim: [Specific claim to verify]

Assess:
1. Are these sources independent? (Different authors, institutions, data sources)
2. Do they agree on the claim?
3. What is the verification strength? (Strong: 3+ independent high-reliability / Moderate: 2 sources, 1 high / Weak: 1 source only / Unverified: no high-reliability sources)
4. Recommendation for use in book
```

### Prompt 3: Bias Detection

```
Analyze this source excerpt for bias:

Excerpt: [Paste relevant text, 200-500 words]

Source: [Title, author, publication]

Detect:
1. Emotional or loaded language
2. One-sided presentation (are counterarguments acknowledged?)
3. Commercial, political, or ideological agenda
4. Conflicts of interest
5. Cherry-picking evidence or data

Provide:
- Bias level (None/Low/Medium/High)
- Specific examples from text
- Impact on reliability (how much to adjust score)
- Usability recommendation
```

---

## Special Cases

### Memoirs and Personal Accounts

**Evaluation**:
- **Authority**: Medium (firsthand but subjective)
- **Evidence**: Low (no external verification)
- **Recency**: Depends on publication date
- **Objectivity**: Low (personal bias inevitable)

**Usage**:
- Valuable for perspective and detail
- Cross-verify facts with other sources
- Great for emotional truth, less for factual accuracy
- Treat as primary source for experience, not objective fact

**Typical reliability**: Medium (5-6 points) if credible author, Low (3-4 points) otherwise

---

### Translated Sources

**Additional considerations**:
- **Translation quality**: Professional vs. machine translation
- **Translator credentials**: Subject expertise helps
- **Original language accessibility**: Can you verify translation?

**Adjustment**: Subtract 1 point if machine-translated without expert review

---

### Archived/Historical Web Sources

**Considerations**:
- **Internet Archive (Wayback Machine)**: Useful for accessing removed content
- **Dead links**: May indicate source no longer maintained
- **Archived date**: Verify content is from correct time period

**Adjustment**: No penalty if archived version is complete and verifiable

---

## Database Storage

Store reliability assessment with each source:

```surql
CREATE source:[source_id] SET
  title = "[source title]",
  url = "[URL]",
  author = "[author name]",
  publication = "[publication name]",
  published_date = "[YYYY-MM-DD]",
  ingested_at = time::now(),

  -- Reliability assessment
  reliability = "[high/medium/low/very_low]",
  reliability_score = [0-10],
  reliability_breakdown = {
    authority: [0-3],
    evidence: [0-3],
    recency: [0-2],
    objectivity: [0-2]
  },

  source_type = "[primary/secondary/tertiary]",
  bias_notes = "[any detected bias]",
  verification_status = "[verified/unverified/disputed]",

  -- Metadata
  domain = "[domain.com]",
  content = "[full text]",
  embedding = $embedding_vector;
```

---

## Quality Assurance

Before ingesting a source, verify:

1. **Minimum reliability**: ≥ 2/10 (reject very low sources)
2. **Evidence requirement**: At least 1 point on Evidence criterion
3. **Author transparency**: Must have author or credible organization
4. **No obvious fraud**: Check for plagiarism, fabrication red flags

**Red flags to reject immediately**:
- Plagiarized content (run excerpts through search)
- Factual errors easily disproven
- Author credentials fabricated (check institutional listings)
- Source has been retracted or debunked

---

## Example Workflow

1. **Discover source** via web search or citation
2. **Initial assessment**: Run through reliability rubric
3. **Score**: Calculate total (0-10)
4. **Assign tier**: High/Medium/Low/Very Low
5. **Decision**:
   - High (8-10): Ingest immediately
   - Medium (5-7): Ingest, prefer cross-verification
   - Low (2-4): Use for leads, verify facts elsewhere
   - Very Low (0-1): Skip unless no alternatives exist
6. **Store**: Save reliability data with source record
7. **Cross-reference**: If making important claim, seek 2+ sources

---

## Continuous Improvement

As corpus grows:

- **Re-evaluate sources**: If better sources found, deprecate weaker ones
- **Track citation usage**: Which sources are cited most? Are they high-reliability?
- **Audit low-reliability usage**: Flag sections relying on low-reliability sources for review
- **Update scores**: If source is retracted, corrected, or updated, adjust reliability

**Query for audit**:
```surql
-- Find sections citing only low-reliability sources
SELECT
  section.id,
  section.chapter,
  count(->cites->source) as total_citations,
  count(->cites->source WHERE reliability = "low" OR reliability = "very_low") as low_reliability_citations
FROM section
WHERE count(->cites->source WHERE reliability = "high" OR reliability = "medium") = 0
ORDER BY chapter, sequence;
```
