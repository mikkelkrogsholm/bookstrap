# Entity Extraction Patterns

This document outlines entity extraction techniques for the research skill, including patterns for different content types, LLM prompts, and quality verification.

## Entity Types and Extraction Patterns

### Character Extraction

#### Extraction Pattern
```javascript
{
  "type": "character",
  "name": "Full Name",
  "aliases": ["Alternative names", "Nicknames"],
  "description": "Brief character description",
  "role": "Protagonist|Antagonist|Supporting|Minor",
  "relationships": [
    {
      "character": "Related Character Name",
      "type": "friend|enemy|family|colleague|romantic",
      "description": "Relationship context"
    }
  ],
  "traits": ["personality trait 1", "trait 2"],
  "appearances": ["Section/Chapter references"],
  "quotes": ["Notable quotes"]
}
```

#### Character Extraction Prompt
```
Extract all characters from the following text. For each character, provide:
- Full name and any aliases/nicknames
- Brief description (1-2 sentences)
- Role in the narrative (protagonist, antagonist, supporting, minor)
- Key personality traits
- Relationships with other characters
- Notable quotes or actions

Text to analyze:
{content}

Return structured JSON matching this schema:
{character_schema}
```

#### Recognition Patterns
- **Proper nouns**: Capitalized names, titles (Mr., Dr., Lady)
- **Pronouns**: He/she/they references after name introduction
- **Dialogue attribution**: "said John", "Mary replied"
- **Descriptive context**: "the detective", "her brother"
- **Action association**: Characters performing actions

### Location Extraction

#### Extraction Pattern
```javascript
{
  "type": "location",
  "name": "Location Name",
  "type": "city|country|building|landmark|region|fictional",
  "description": "Location description",
  "geographic_context": {
    "continent": "Continent name",
    "country": "Country name",
    "region": "Region/State/Province",
    "coordinates": "Lat/Long if available"
  },
  "significance": "Why this location matters",
  "events": ["Events that occurred here"],
  "appearances": ["Where mentioned in text"],
  "related_locations": ["Connected locations"]
}
```

#### Location Extraction Prompt
```
Extract all locations mentioned in the following text. For each location:
- Name and type (city, building, landmark, etc.)
- Geographic context (country, region, coordinates if available)
- Description and significance
- Events associated with this location
- Relationships to other locations

Text to analyze:
{content}

Return structured JSON matching this schema:
{location_schema}
```

#### Recognition Patterns
- **Proper nouns**: Capitalized place names
- **Prepositions**: "in Paris", "at the library", "near the river"
- **Directional context**: "north of the city", "across the street"
- **Geographic hierarchy**: "London, England", "New York City, USA"
- **Landmark indicators**: "the tower", "Mount Everest"

### Event Extraction

#### Extraction Pattern
```javascript
{
  "type": "event",
  "name": "Event Name",
  "description": "What happened",
  "date": {
    "exact": "YYYY-MM-DD or specific date",
    "approximate": "circa 1850s|early 2000s",
    "relative": "before Event X|after Event Y"
  },
  "location": "Where it occurred",
  "participants": [
    {
      "name": "Participant name",
      "role": "Role in event"
    }
  ],
  "causes": ["What led to this event"],
  "consequences": ["What resulted from this event"],
  "related_events": ["Connected events"],
  "significance": "Why this event matters"
}
```

#### Event Extraction Prompt
```
Extract all significant events from the following text. For each event:
- Name or brief title
- Description of what happened
- When it occurred (exact date, approximate, or relative timing)
- Where it occurred
- Who participated and their roles
- What caused the event
- What consequences resulted
- Significance in the broader narrative

Text to analyze:
{content}

Return structured JSON matching this schema:
{event_schema}
```

#### Recognition Patterns
- **Action verbs**: "occurred", "happened", "took place", "resulted"
- **Temporal markers**: "in 1945", "yesterday", "after the war"
- **Causal language**: "because of", "led to", "caused by"
- **Sequential indicators**: "first", "then", "finally", "subsequently"
- **Impact language**: "resulted in", "changed", "affected"

### Concept Extraction

#### Extraction Pattern
```javascript
{
  "type": "concept",
  "name": "Concept Name",
  "category": "theory|ideology|principle|theme|motif",
  "definition": "What this concept means",
  "explanation": "Detailed explanation (2-3 sentences)",
  "examples": ["Concrete examples from text"],
  "related_concepts": [
    {
      "name": "Related concept",
      "relationship": "contradicts|supports|extends|derives from"
    }
  ],
  "context": "Where/how this concept appears",
  "significance": "Why this concept matters"
}
```

#### Concept Extraction Prompt
```
Extract all important concepts, theories, themes, and ideas from the following text. For each concept:
- Name or label
- Category (theory, ideology, theme, etc.)
- Clear definition
- Detailed explanation
- Concrete examples from the text
- Related concepts and their relationships
- Significance in the text

Text to analyze:
{content}

Return structured JSON matching this schema:
{concept_schema}
```

#### Recognition Patterns
- **Abstract nouns**: "democracy", "justice", "freedom"
- **Technical terms**: Domain-specific vocabulary
- **Repeated themes**: Recurring ideas across text
- **Definitional language**: "is defined as", "means that", "refers to"
- **Comparison language**: "unlike", "similar to", "contrasts with"

## Relationship Auto-Detection Patterns

### Character Relationships
```javascript
// Relationship indicators
{
  "family": ["father", "mother", "son", "daughter", "brother", "sister", "parent", "child"],
  "romantic": ["lover", "spouse", "husband", "wife", "partner", "beloved"],
  "professional": ["colleague", "boss", "employee", "mentor", "student", "rival"],
  "social": ["friend", "enemy", "ally", "opponent", "acquaintance"],
  "hierarchical": ["superior", "subordinate", "leader", "follower"]
}
```

#### Detection Algorithm
1. **Proximity analysis**: Characters mentioned in same sentence/paragraph
2. **Action patterns**: Interactions between characters (talking, fighting, helping)
3. **Descriptor words**: "her friend", "his enemy", "their mentor"
4. **Dialogue patterns**: Characters conversing together
5. **Emotional language**: Feelings expressed toward other characters

### Location Relationships
```javascript
{
  "spatial": ["near", "inside", "outside", "adjacent to", "across from"],
  "hierarchical": ["capital of", "suburb of", "neighborhood in"],
  "functional": ["connected to", "route between", "gateway to"]
}
```

### Event Relationships
```javascript
{
  "temporal": ["before", "after", "during", "simultaneous with"],
  "causal": ["caused by", "led to", "resulted from", "triggered"],
  "thematic": ["related to", "similar to", "contradicts"]
}
```

### Concept Relationships
```javascript
{
  "hierarchical": ["subset of", "example of", "category of"],
  "logical": ["contradicts", "supports", "extends", "refines"],
  "evolutionary": ["derives from", "developed into", "replaced by"]
}
```

## Timeline Extraction from Dates/Sequences

### Date Recognition Patterns
```javascript
// Explicit dates
"YYYY-MM-DD": /\d{4}-\d{2}-\d{2}/
"Month DD, YYYY": /(?:January|February|...|December)\s+\d{1,2},\s+\d{4}/
"DD/MM/YYYY": /\d{1,2}\/\d{1,2}\/\d{4}/

// Relative dates
"approximate": /circa|approximately|about|around\s+\d{4}/
"decades": /\d{4}s/  // "1850s"
"centuries": /\d{1,2}(?:st|nd|rd|th)\s+century/

// Sequence indicators
"first|second|third": /first|second|third|fourth|fifth/
"temporal": /before|after|during|then|next|finally|meanwhile/
```

### Timeline Construction Algorithm

1. **Extract all temporal markers**
```javascript
const temporalMarkers = {
  explicit_dates: [],    // Exact dates found
  relative_dates: [],    // "three days later"
  sequence_words: [],    // "first", "then", "finally"
  duration_markers: []   // "for two years", "lasted a week"
};
```

2. **Associate events with dates**
```javascript
const timelineEvents = events.map(event => ({
  event: event,
  date: extractDate(event),
  confidence: calculateConfidence(event.date)
}));
```

3. **Sort chronologically**
```javascript
const sortedEvents = timelineEvents.sort((a, b) => {
  if (a.date.exact && b.date.exact) {
    return compareDates(a.date.exact, b.date.exact);
  }
  // Handle approximate dates, relative sequences
});
```

4. **Identify gaps and overlaps**
```javascript
const timeline = {
  events: sortedEvents,
  gaps: identifyTemporalGaps(sortedEvents),
  concurrent: identifyConcurrentEvents(sortedEvents)
};
```

### Timeline Extraction Prompt
```
Create a chronological timeline from the following text. For each event:
- Identify exact dates, approximate dates, or relative timing
- Determine the sequence of events
- Note concurrent events
- Identify any temporal gaps

Text to analyze:
{content}

Return a timeline in this format:
{timeline_schema}
```

## LLM Prompts for Extraction

### Master Extraction Prompt Template
```
You are an expert at extracting structured information from text. Your task is to extract {entity_type} from the provided content.

EXTRACTION REQUIREMENTS:
- Extract ALL instances of {entity_type}
- Provide complete and accurate information
- Use the exact JSON schema provided
- Include confidence scores (0.0-1.0) for each extraction
- Note any ambiguities or uncertainties

ENTITY TYPE: {entity_type}
SCHEMA:
{json_schema}

CONTENT TO ANALYZE:
{content}

OUTPUT FORMAT:
Return valid JSON only, no additional text.
```

### Multi-Entity Extraction Prompt
```
Extract all entities (characters, locations, events, concepts) from the following text.

For each entity type:
- CHARACTERS: Names, descriptions, roles, relationships
- LOCATIONS: Names, types, geographic context, significance
- EVENTS: What happened, when, where, who was involved
- CONCEPTS: Themes, ideas, theories, their definitions and relationships

Return structured JSON with separate arrays for each entity type:
{
  "characters": [...],
  "locations": [...],
  "events": [...],
  "concepts": [...]
}

Text to analyze:
{content}
```

### Relationship Extraction Prompt
```
Analyze the relationships between entities in the following text.

For each relationship found:
- Entity A (name and type)
- Relationship type (family, professional, spatial, causal, etc.)
- Entity B (name and type)
- Description of the relationship
- Context/evidence from the text

Return JSON array of relationships:
{relationship_schema}

Text to analyze:
{content}
```

## Extraction Quality Verification

### Confidence Scoring
```javascript
function calculateConfidence(extraction) {
  let score = 1.0;

  // Penalties
  if (!extraction.name) score -= 0.5;
  if (!extraction.description) score -= 0.2;
  if (extraction.ambiguous_reference) score -= 0.3;
  if (extraction.indirect_mention) score -= 0.2;

  // Bonuses
  if (extraction.multiple_mentions) score += 0.1;
  if (extraction.explicit_definition) score += 0.2;

  return Math.max(0.0, Math.min(1.0, score));
}
```

### Validation Checks
1. **Completeness**: All required fields present?
2. **Consistency**: No contradictory information?
3. **Accuracy**: Information matches source text?
4. **Uniqueness**: No duplicate entities?
5. **Relationship validity**: Referenced entities exist?

### Quality Verification Process
```javascript
function verifyExtraction(entities, sourceText) {
  const issues = [];

  // Check for required fields
  entities.forEach(entity => {
    if (!entity.name) issues.push(`Missing name for entity: ${entity}`);
    if (!entity.type) issues.push(`Missing type for entity: ${entity.name}`);
  });

  // Check for duplicates
  const names = entities.map(e => e.name.toLowerCase());
  const duplicates = names.filter((n, i) => names.indexOf(n) !== i);
  if (duplicates.length > 0) {
    issues.push(`Duplicate entities found: ${duplicates.join(', ')}`);
  }

  // Verify relationships
  entities.forEach(entity => {
    if (entity.relationships) {
      entity.relationships.forEach(rel => {
        const exists = entities.some(e => e.name === rel.character);
        if (!exists) {
          issues.push(`Referenced entity not found: ${rel.character}`);
        }
      });
    }
  });

  return {
    valid: issues.length === 0,
    issues: issues,
    quality_score: calculateQualityScore(entities, issues)
  };
}
```

## Handling Ambiguous Entities

### Ambiguity Types
1. **Name ambiguity**: Same name refers to different entities
2. **Pronoun resolution**: Unclear pronoun references
3. **Partial information**: Incomplete entity descriptions
4. **Context-dependent meaning**: Entity meaning varies by context
5. **Implicit references**: Entity implied but not explicitly named

### Disambiguation Strategies

#### 1. Context Analysis
```javascript
function disambiguateByContext(entity, context) {
  // Check surrounding text for clarifying information
  const contextWindow = getContextWindow(entity.position, 100);

  // Look for distinguishing features
  const features = extractDistinguishingFeatures(contextWindow);

  // Match against known entities
  return findBestMatch(entity, features, knownEntities);
}
```

#### 2. Coreference Resolution
```javascript
function resolveCoreference(pronoun, candidates, context) {
  // Find most recent compatible entity
  const compatible = candidates.filter(c =>
    isGenderCompatible(pronoun, c) &&
    isNumberCompatible(pronoun, c)
  );

  // Use proximity and semantic compatibility
  return selectBestCandidate(pronoun, compatible, context);
}
```

#### 3. Entity Merging
```javascript
function mergeAmbiguousEntities(entity1, entity2) {
  if (isSameEntity(entity1, entity2)) {
    return {
      ...entity1,
      aliases: [...entity1.aliases, ...entity2.aliases],
      descriptions: mergeDescriptions(entity1, entity2),
      appearances: [...entity1.appearances, ...entity2.appearances],
      confidence: calculateMergedConfidence(entity1, entity2)
    };
  }
  return null; // Not the same entity
}
```

#### 4. Ambiguity Marking
```javascript
{
  "type": "character",
  "name": "John",
  "ambiguity": {
    "marked": true,
    "reason": "Multiple characters named John",
    "candidates": [
      {"name": "John Smith", "context": "Chapter 1-5"},
      {"name": "John Doe", "context": "Chapter 6-10"}
    ],
    "confidence": 0.6
  }
}
```

### Ambiguity Resolution Prompt
```
The following entity extraction contains ambiguous references. Please resolve ambiguities by:
- Using context clues to determine which entity is referenced
- Creating separate entities for clearly distinct individuals/places
- Merging entities that clearly refer to the same individual/place
- Marking remaining ambiguities with explanation

Ambiguous extractions:
{ambiguous_entities}

Source text:
{content}

Return disambiguated entities in JSON format.
```

## Content Type-Specific Patterns

### Fiction/Narrative Content
- **Focus**: Characters, plot events, settings, themes
- **Character importance**: Track protagonist vs. supporting roles
- **Plot structure**: Beginning, rising action, climax, resolution
- **Theme extraction**: Recurring motifs, symbolic elements

### Historical Documents
- **Focus**: Events, dates, locations, historical figures
- **Date precision**: Exact dates critical, verify across sources
- **Location context**: Geographic and political context of the time
- **Causal relationships**: Events leading to other events

### Academic Papers
- **Focus**: Concepts, theories, methodologies, findings
- **Citation tracking**: Extract referenced works
- **Methodology extraction**: Research methods used
- **Results/conclusions**: Key findings and implications

### News Articles
- **Focus**: Events, people, locations, quotes
- **Timeliness**: Recent dates, current events
- **Attribution**: Who said what, source credibility
- **Fact vs. opinion**: Distinguish factual claims from commentary

## Output JSON Schemas

### Character Schema
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "type": {"const": "character"},
    "name": {"type": "string"},
    "aliases": {"type": "array", "items": {"type": "string"}},
    "description": {"type": "string"},
    "role": {"enum": ["protagonist", "antagonist", "supporting", "minor"]},
    "relationships": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "character": {"type": "string"},
          "type": {"type": "string"},
          "description": {"type": "string"}
        },
        "required": ["character", "type"]
      }
    },
    "traits": {"type": "array", "items": {"type": "string"}},
    "appearances": {"type": "array", "items": {"type": "string"}},
    "quotes": {"type": "array", "items": {"type": "string"}},
    "confidence": {"type": "number", "minimum": 0, "maximum": 1}
  },
  "required": ["type", "name"]
}
```

### Location Schema
```json
{
  "$schema": "http://json-schema.org/draft/07/schema#",
  "type": "object",
  "properties": {
    "type": {"const": "location"},
    "name": {"type": "string"},
    "location_type": {"enum": ["city", "country", "building", "landmark", "region", "fictional"]},
    "description": {"type": "string"},
    "geographic_context": {
      "type": "object",
      "properties": {
        "continent": {"type": "string"},
        "country": {"type": "string"},
        "region": {"type": "string"},
        "coordinates": {"type": "string"}
      }
    },
    "significance": {"type": "string"},
    "events": {"type": "array", "items": {"type": "string"}},
    "appearances": {"type": "array", "items": {"type": "string"}},
    "related_locations": {"type": "array", "items": {"type": "string"}},
    "confidence": {"type": "number", "minimum": 0, "maximum": 1}
  },
  "required": ["type", "name", "location_type"]
}
```

### Event Schema
```json
{
  "$schema": "http://json-schema.org/draft/07/schema#",
  "type": "object",
  "properties": {
    "type": {"const": "event"},
    "name": {"type": "string"},
    "description": {"type": "string"},
    "date": {
      "type": "object",
      "properties": {
        "exact": {"type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$"},
        "approximate": {"type": "string"},
        "relative": {"type": "string"}
      }
    },
    "location": {"type": "string"},
    "participants": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "name": {"type": "string"},
          "role": {"type": "string"}
        },
        "required": ["name"]
      }
    },
    "causes": {"type": "array", "items": {"type": "string"}},
    "consequences": {"type": "array", "items": {"type": "string"}},
    "related_events": {"type": "array", "items": {"type": "string"}},
    "significance": {"type": "string"},
    "confidence": {"type": "number", "minimum": 0, "maximum": 1}
  },
  "required": ["type", "name", "description"]
}
```

### Concept Schema
```json
{
  "$schema": "http://json-schema.org/draft/07/schema#",
  "type": "object",
  "properties": {
    "type": {"const": "concept"},
    "name": {"type": "string"},
    "category": {"enum": ["theory", "ideology", "principle", "theme", "motif", "other"]},
    "definition": {"type": "string"},
    "explanation": {"type": "string"},
    "examples": {"type": "array", "items": {"type": "string"}},
    "related_concepts": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "name": {"type": "string"},
          "relationship": {"type": "string"}
        },
        "required": ["name", "relationship"]
      }
    },
    "context": {"type": "string"},
    "significance": {"type": "string"},
    "confidence": {"type": "number", "minimum": 0, "maximum": 1}
  },
  "required": ["type", "name", "definition"]
}
```

### Complete Extraction Schema
```json
{
  "$schema": "http://json-schema.org/draft/07/schema#",
  "type": "object",
  "properties": {
    "characters": {"type": "array", "items": {"$ref": "#/definitions/character"}},
    "locations": {"type": "array", "items": {"$ref": "#/definitions/location"}},
    "events": {"type": "array", "items": {"$ref": "#/definitions/event"}},
    "concepts": {"type": "array", "items": {"$ref": "#/definitions/concept"}},
    "relationships": {"type": "array", "items": {"$ref": "#/definitions/relationship"}},
    "timeline": {"$ref": "#/definitions/timeline"},
    "metadata": {
      "type": "object",
      "properties": {
        "source": {"type": "string"},
        "extraction_date": {"type": "string"},
        "confidence_threshold": {"type": "number"}
      }
    }
  }
}
```
