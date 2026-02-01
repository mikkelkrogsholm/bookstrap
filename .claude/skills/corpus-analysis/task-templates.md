# Research Task Generation Templates

Templates for creating structured research tasks based on detected knowledge gaps. Use these to generate actionable, prioritized research work for filling corpus gaps.

---

## Task Structure Overview

Every research task should include:

1. **Priority level** (CRITICAL, HIGH, MEDIUM, LOW)
2. **Gap type** (entity, event, source, conceptual, relationship)
3. **Blocking context** (which sections/chapters depend on this)
4. **Research questions** (specific, answerable queries)
5. **Success criteria** (how to know the gap is resolved)
6. **Search strategy** (where to look, what keywords to use)
7. **Expected outcomes** (entities, sources, relationships to create)

---

## Template 1: Entity Gap (Missing Character/Location/Concept)

**Use when**: BRD mentions an entity that doesn't exist in corpus, or exists with sparse information.

```markdown
### Research Task: [Entity Name]

**Priority**: [CRITICAL/HIGH/MEDIUM/LOW]
**Type**: Entity Gap ([character/location/concept])
**Blocking**: [Chapter X Section Y], [Chapter Z]
**Created**: [YYYY-MM-DD]

#### Context
- **Mentioned in BRD**: [Which sections reference this entity]
- **Current corpus knowledge**: [What we already know, if anything]
- **Gap**: [What's missing: full description / relationships / timeline / supporting sources]

#### Research Questions
1. [Specific question about entity background/history]
2. [Question about entity's role/significance]
3. [Question about relationships to other entities]
4. [Question about timeline/chronology]

#### Success Criteria
- [ ] CREATE/UPDATE entity record with description (≥100 chars)
- [ ] Identify at least 2 high/medium reliability sources supporting this entity
- [ ] Establish at least [N] relationships (->knows, ->located_in, etc.)
- [ ] Add timeline anchors (dates, sequence numbers, or event connections)
- [ ] Resolve knowledge_gap:[gap_id]

#### Search Strategy
**Primary sources**: [Archives, historical documents, primary literature]
**Academic sources**: [Scholarly databases, journals, monographs]
**Keywords**: "[keyword 1]", "[keyword 2]", "[keyword 3]"
**Domains to check**: [specific websites, databases]

#### Expected Database Changes
```surql
-- Entity creation/update
CREATE/UPDATE [entity_type]:[entity_id] SET
  name = "[entity name]",
  description = "[extracted description]",
  embedding = $embedding_vector;

-- Relationships
RELATE [entity]->relationship_type->[related_entity];

-- Source support
RELATE source:[source_id]->supports->[entity];
```

#### Fallback Plan
If research fails: [How to proceed without this information, or lower-priority alternative approach]
```

**Example**:

```markdown
### Research Task: Beaulieu SOE Training Facility

**Priority**: HIGH
**Type**: Entity Gap (location)
**Blocking**: Chapter 3 Section 2 (Training Sequence), Chapter 4 Section 1 (Deployment Prep)
**Created**: 2025-01-15

#### Context
- **Mentioned in BRD**: Chapter 3 describes protagonist's wireless operator training at Beaulieu
- **Current corpus knowledge**: Name only, no description or historical details
- **Gap**: Need physical description, training protocols, historical context (dates, structure)

#### Research Questions
1. What was Beaulieu's role in SOE training during WWII?
2. What specific training occurred there for wireless operators?
3. What was the facility's physical layout and location?
4. What were the dates of operation and key personnel?

#### Success Criteria
- [x] UPDATE location:beaulieu with full description (≥100 chars)
- [ ] Identify at least 2 high/medium reliability sources (archives, scholarly books)
- [ ] Establish relationships: ->located_in->location:england, <-trains_at<-character:protagonist
- [ ] Add timeline: date range (1942-1945), sequence in training progression
- [ ] Resolve knowledge_gap:gap_023

#### Search Strategy
**Primary sources**: UK National Archives, Imperial War Museum archives
**Academic sources**: JSTOR, Google Scholar ("SOE training" + Beaulieu)
**Keywords**: "Beaulieu SOE", "Special Operations Executive training", "wireless operator training 1942"
**Domains to check**: nationalarchives.gov.uk, iwm.org.uk

#### Expected Database Changes
```surql
UPDATE location:beaulieu SET
  description = "SOE training facility in Hampshire, England...",
  embedding = $embedding_vector;

RELATE location:beaulieu->located_in->location:hampshire;
RELATE source:national_archives_soe->supports->location:beaulieu;
```

#### Fallback Plan
If detailed primary sources unavailable: Use secondary historical accounts from reputable WWII historians, flag as medium-reliability, focus on general SOE training protocols.
```

---

## Template 2: Event Gap (Missing or Sparse Timeline Event)

**Use when**: BRD requires an event that isn't in the timeline, or an event lacks date/sequence/details.

```markdown
### Research Task: [Event Name]

**Priority**: [CRITICAL/HIGH/MEDIUM/LOW]
**Type**: Event Gap
**Blocking**: [Chapter X Section Y], [Timeline consistency]
**Created**: [YYYY-MM-DD]

#### Context
- **Event significance**: [Why this event matters to the narrative/argument]
- **Current timeline position**: [Where it should fit in sequence, if known]
- **Gap**: [Missing: date / sequence / participants / description / causal relationships]

#### Research Questions
1. When did this event occur? (Exact date or approximate timeframe)
2. Who was involved? (Key participants, witnesses)
3. What were the causes and consequences?
4. How does this event relate to other timeline events?

#### Success Criteria
- [ ] CREATE event record with name, description, date (or date range)
- [ ] Assign sequence number in timeline
- [ ] Establish temporal relationships (->precedes, ->follows)
- [ ] Link to participants (characters, locations)
- [ ] Identify 2+ sources documenting this event
- [ ] Resolve knowledge_gap:[gap_id]

#### Search Strategy
**Primary sources**: [Archival documents, eyewitness accounts, official records]
**Secondary sources**: [Historical analyses, biographies, chronologies]
**Keywords**: "[event name]", "[date/year]", "[key participant names]"

#### Expected Database Changes
```surql
CREATE event:[event_id] SET
  name = "[event name]",
  description = "[what happened]",
  date = "YYYY-MM-DD",
  sequence = [N];

RELATE event:[prev_event]->precedes->event:[event_id];
RELATE event:[event_id]->precedes->event:[next_event];
RELATE character:[participant]->participates_in->event:[event_id];
```

#### Fallback Plan
If exact date unavailable: [Use approximate date or relative sequence, flag uncertainty]
```

**Example**:

```markdown
### Research Task: Protagonist's First Wireless Transmission to London

**Priority**: CRITICAL
**Type**: Event Gap
**Blocking**: Chapter 5 Section 3 (First Mission), Timeline integrity
**Created**: 2025-01-15

#### Context
- **Event significance**: Protagonist's first successful field transmission is a major plot milestone
- **Current timeline position**: Should occur after training (seq 8-10), before network discovery (seq 15)
- **Gap**: Need exact date, transmission protocols, success/failure details, emotional context

#### Research Questions
1. When did SOE wireless operators typically make first transmissions after deployment?
2. What were standard transmission protocols (times, frequencies, security measures)?
3. What challenges or failures were common in first transmissions?
4. How long did typical transmissions last?

#### Success Criteria
- [x] CREATE event:first_transmission with description
- [ ] Assign date (likely 1943-02-15 based on deployment timeline)
- [ ] Sequence: 12 (after deployment, before network operations)
- [ ] Link to character:protagonist, location:safehouse_lyon
- [ ] Establish ->precedes->event:network_contact
- [ ] Find 2+ sources on SOE wireless protocols
- [ ] Resolve knowledge_gap:gap_031

#### Search Strategy
**Primary sources**: SOE wireless operator memoirs, declassified signals intelligence
**Secondary sources**: WWII signals history, SOE operational histories
**Keywords**: "SOE wireless transmission protocol", "first radio contact London", "F Section operations 1943"

#### Expected Database Changes
```surql
CREATE event:first_transmission SET
  name = "First wireless transmission to London",
  description = "Protagonist successfully establishes contact with Baker Street...",
  date = "1943-02-15T22:00:00Z",
  sequence = 12;

RELATE event:deployment->precedes->event:first_transmission;
RELATE character:protagonist->participates_in->event:first_transmission;
```

#### Fallback Plan
Use composite evidence from multiple operators' experiences if specific date unavailable.
```

---

## Template 3: Source Coverage Gap (Topic Needs More Sources)

**Use when**: A BRD topic or concept has insufficient source support (0-1 sources).

```markdown
### Research Task: Source Coverage for [Topic]

**Priority**: [CRITICAL/HIGH/MEDIUM/LOW]
**Type**: Source Gap
**Blocking**: [Sections requiring this topic]
**Created**: [YYYY-MM-DD]

#### Context
- **Topic**: [Concept or theme needing sources]
- **Current source count**: [0-1]
- **Current source reliability**: [high/medium/low, if applicable]
- **Gap**: Need [N] additional sources, preferably [reliability level]

#### Research Questions
1. [What are the key aspects of this topic to document?]
2. [What evidence or examples support claims about this topic?]
3. [What are authoritative sources on this topic?]
4. [Are there primary sources available?]

#### Success Criteria
- [ ] Ingest at least [N] sources on topic
- [ ] At least [N] sources should be high/medium reliability
- [ ] Sources should cover [specific aspects of topic]
- [ ] CREATE/UPDATE concept:[concept_id] with enriched description
- [ ] RELATE sources to concept via ->supports->
- [ ] Resolve knowledge_gap:[gap_id]

#### Search Strategy
**Source types needed**: [Primary/Secondary/Academic/Journalism]
**Databases**: [JSTOR, Google Scholar, Archive.org, etc.]
**Keywords**: "[keyword 1]", "[keyword 2]"
**Domain filters**: [site:.edu, site:.gov, etc.]

#### Expected Database Changes
```surql
-- Ingest sources
CREATE source:[source_id] SET
  title = "[source title]",
  url = "[URL]",
  reliability = "[high/medium/low]",
  source_type = "[primary/secondary/tertiary]";

-- Link to concept
RELATE source:[source_id]->supports->concept:[concept_id];
```

#### Fallback Plan
If high-reliability sources unavailable: [Accept medium-reliability with cross-verification requirement]
```

**Example**:

```markdown
### Research Task: Source Coverage for Lyon Resistance Networks 1943

**Priority**: HIGH
**Type**: Source Gap
**Blocking**: Chapter 6 (Lyon Operations), Chapter 7 (Network Exposure)
**Created**: 2025-01-15

#### Context
- **Topic**: Structure and operations of Lyon resistance networks in 1943
- **Current source count**: 1 (Wikipedia - low reliability)
- **Current source reliability**: Low
- **Gap**: Need 3+ high/medium reliability sources on Lyon resistance

#### Research Questions
1. What were the major resistance networks operating in Lyon in 1943?
2. Who were the key figures and their roles?
3. What operations did they conduct?
4. What were relationships with SOE and Free French?

#### Success Criteria
- [ ] Ingest at least 3 sources on Lyon resistance
- [ ] At least 2 sources should be high/medium reliability
- [ ] Sources should cover network structure, key figures, operations
- [ ] UPDATE concept:lyon_resistance with detailed description
- [ ] Create character records for network leaders
- [ ] Resolve knowledge_gap:gap_045

#### Search Strategy
**Source types needed**: Primary (archives), Secondary (scholarly histories)
**Databases**: UK National Archives, French resistance archives, Google Scholar
**Keywords**: "Lyon resistance 1943", "résistance lyonnaise", "SOE F Section Lyon"
**Domain filters**: site:.gov.uk, site:archives.fr

#### Expected Database Changes
```surql
CREATE source:lyon_resistance_history SET
  title = "The Resistance in Lyon 1940-1944",
  reliability = "high",
  source_type = "secondary";

RELATE source:lyon_resistance_history->supports->concept:lyon_resistance;
```

#### Fallback Plan
If archival access limited: Use well-cited secondary sources from reputable historians.
```

---

## Template 4: Relationship Gap (Missing Entity Connections)

**Use when**: Entities exist but lack relationship edges in the knowledge graph.

```markdown
### Research Task: Relationship Mapping for [Entity/Theme]

**Priority**: [CRITICAL/HIGH/MEDIUM/LOW]
**Type**: Relationship Gap
**Blocking**: [Sections requiring these connections]
**Created**: [YYYY-MM-DD]

#### Context
- **Entities involved**: [List entities that should be connected]
- **Missing relationships**: [->knows, ->located_in, ->caused_by, etc.]
- **Impact**: [Why these relationships matter for narrative/argument]

#### Research Questions
1. How are these entities connected?
2. What is the nature of their relationship?
3. When did this relationship form/change?
4. What evidence supports this connection?

#### Success Criteria
- [ ] Establish [N] relationship edges between entities
- [ ] Each relationship supported by source evidence
- [ ] Add relationship metadata (date formed, strength, description)
- [ ] Resolve knowledge_gap:[gap_id]

#### Search Strategy
**Focus**: [Biographies, interaction records, organizational charts, etc.]
**Keywords**: "[entity1] [entity2]", "[relationship type]"

#### Expected Database Changes
```surql
RELATE [entity1]->[relationship_type]->[entity2] SET
  formed_date = "[date]",
  description = "[nature of relationship]",
  source = source:[source_id];
```
```

---

## Template 5: Conceptual/Thematic Gap

**Use when**: BRD requires understanding of a theme, theory, or abstract concept.

```markdown
### Research Task: Conceptual Research on [Theme/Theory]

**Priority**: [CRITICAL/HIGH/MEDIUM/LOW]
**Type**: Conceptual Gap
**Blocking**: [Sections requiring this understanding]
**Created**: [YYYY-MM-DD]

#### Context
- **Concept**: [Theme, theory, or abstract idea]
- **BRD requirement**: [Why this concept is needed]
- **Current understanding**: [What we know so far]
- **Gap**: [Missing depth, examples, counter-arguments, scholarly perspectives]

#### Research Questions
1. [What is the core definition/framework of this concept?]
2. [What are key scholarly perspectives or debates?]
3. [What are concrete examples or case studies?]
4. [What are limitations or counter-arguments?]

#### Success Criteria
- [ ] CREATE concept:[concept_id] with comprehensive description
- [ ] Identify 3+ sources with diverse perspectives
- [ ] Extract concrete examples or case studies
- [ ] Establish relationships to other concepts (->related_to)
- [ ] Link to relevant characters/events where concept applies
- [ ] Resolve knowledge_gap:[gap_id]

#### Search Strategy
**Source types**: Academic journals, theoretical works, case studies
**Databases**: JSTOR, Google Scholar, specialized databases
**Keywords**: "[concept name]", "[theoretical framework]", "[application domain]"

#### Expected Database Changes
```surql
CREATE concept:[concept_id] SET
  name = "[concept name]",
  description = "[comprehensive explanation]",
  type = "theme" | "theory" | "argument";

RELATE source:[source_id]->supports->concept:[concept_id];
RELATE concept:[concept_id]->related_to->concept:[related_concept];
```
```

---

## Priority Assignment Criteria

Assign priority based on these factors:

### CRITICAL Priority
- Blocks 5+ sections across multiple chapters
- Core to BRD thesis/premise (without this, book doesn't work)
- Timeline-essential (early chapters need it immediately)
- No viable fallback or workaround

### HIGH Priority
- Blocks 3-4 sections
- Important to narrative arc or key argument
- Needed within next 2 writing sessions
- Fallback exists but is significantly weaker

### MEDIUM Priority
- Blocks 1-2 sections
- Enriches but not essential
- Needed eventually but not immediately
- Good fallback exists

### LOW Priority
- Doesn't block any section
- Nice-to-have detail or enhancement
- Can be added in editing pass
- Background/contextual knowledge

---

## Task Generation Workflow

1. **Run gap detection queries** (`gap-queries.surql`)
2. **Identify gap type** (entity, event, source, relationship, conceptual)
3. **Select template** matching gap type
4. **Fill in context** from BRD and corpus
5. **Determine priority** using criteria above
6. **Generate search strategy** based on topic and source types
7. **Store as knowledge_gap**:
   ```surql
   CREATE knowledge_gap SET
     question = "[primary research question]",
     context = "[full task description from template]",
     priority = "[critical/high/medium/low]",
     category = "[entity/event/source/relationship/conceptual]",
     resolved = false,
     created_at = time::now();
   ```
8. **Link to blocking sections**:
   ```surql
   RELATE knowledge_gap:[gap_id]->blocks->brd_section:[section_id];
   ```

---

## Example Task Outputs

### High Priority Entity Gap

```markdown
Priority: HIGH
Type: Entity Gap (character)
Blocking: ch3_sec2, ch4_sec1, ch5_sec3
Question: Who was Virginia Hall and what was her role in Lyon resistance operations?
Context: BRD mentions Virginia Hall as key SOE figure protagonist interacts with. Currently no character record exists.
Success: CREATE character:virginia_hall with description, relationships, timeline
Search: UK National Archives + SOE histories + "Virginia Hall" + Lyon + 1943
```

### Medium Priority Source Gap

```markdown
Priority: MEDIUM
Type: Source Gap
Blocking: ch6_sec1
Question: What were Gestapo counter-intelligence methods in occupied Lyon?
Context: Single low-reliability source (blog post). Need academic/primary sources.
Success: Ingest 2+ high/medium reliability sources on Gestapo Lyon operations
Search: JSTOR + Google Scholar + "Gestapo Lyon 1943" + counter-intelligence
```

### Low Priority Relationship Gap

```markdown
Priority: LOW
Type: Relationship Gap
Blocking: None (enrichment only)
Question: What were the social connections between SOE agents in Lyon network?
Context: Individual characters exist but no ->knows-> relationships mapped.
Success: Establish 5+ ->knows-> edges between character records
Search: SOE personnel files + memoirs + "Lyon network relationships"
```

---

## Automation Hints

These templates can be partially automated:

1. **Gap detection**: Automated via `gap-queries.surql`
2. **Priority assignment**: Rule-based on blocking section count + BRD importance
3. **Template selection**: Based on gap type from query results
4. **Search query generation**: LLM-generated from entity names + context
5. **Success criteria**: Templated based on gap type

**Manual review needed**:
- Priority edge cases
- Search strategy refinement
- Fallback plans
- Success criteria specifics
