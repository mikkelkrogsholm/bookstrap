-- ============================================================================
-- Graph Traversal Query Patterns
-- ============================================================================
-- Patterns for traversing relationships between entities using SurrealDB's
-- native graph capabilities with RELATE statements and edge tables.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- BASIC GRAPH TRAVERSAL
-- ----------------------------------------------------------------------------

-- 1. Single-hop outbound traversal
-- Get all sections where Anna appears
SELECT ->appears_in->section.*
FROM character:anna;


-- 2. Single-hop inbound traversal
-- Get all characters appearing in a section
SELECT <-appears_in<-character.*
FROM section:ch3_s2;


-- 3. Bidirectional traversal
-- Get both characters and sections related to Anna
SELECT
    ->appears_in->section.* AS sections,
    <-knows<-character.* AS known_by
FROM character:anna;


-- 4. Multi-hop traversal
-- Get Anna's friends' friends (2 hops)
SELECT ->knows->character->knows->character.*
FROM character:anna;


-- ----------------------------------------------------------------------------
-- CHARACTER RELATIONSHIP PATTERNS
-- ----------------------------------------------------------------------------

-- 5. Character relationship network
-- Get complete relationship map for a character
SELECT
    c.name AS character,
    ->knows->character.name AS knows,
    <-knows<-character.name AS known_by,
    ->appears_in->section.id AS appearances
FROM character c
WHERE c.id = $character_id;


-- 6. Find mutual relationships
-- Characters who know each other (bidirectional)
SELECT
    c1.name AS character1,
    c2.name AS character2
FROM character c1->knows->character c2
WHERE EXISTS (
    SELECT * FROM character c2->knows->character c1
);


-- 7. Character co-occurrence
-- Find characters who appear in same sections
SELECT
    c1.name AS character1,
    c2.name AS character2,
    s.id AS shared_section,
    s.sequence
FROM character c1->appears_in->section s<-appears_in<-character c2
WHERE c1.id != c2.id
ORDER BY s.sequence;


-- 8. Character introduction sequence
-- Get characters in order they were introduced
SELECT
    c.name,
    c.introduced_in->sequence AS intro_sequence,
    c.introduced_in->id AS intro_section
FROM character c
WHERE c.introduced_in IS NOT NONE
ORDER BY intro_sequence ASC;


-- ----------------------------------------------------------------------------
-- CITATION AND SOURCE PATTERNS
-- ----------------------------------------------------------------------------

-- 9. Citation chain from section to sources
-- Get all sources cited by a section
SELECT
    s.id AS section,
    ->cites->source.title AS cited_sources,
    ->cites->source.reliability AS reliability
FROM section s
WHERE s.id = $section_id;


-- 10. Source usage tracking
-- Find all sections that cite a source
SELECT
    src.title AS source,
    <-cites<-section.id AS citing_sections,
    COUNT(<-cites<-section) AS citation_count
FROM source src
WHERE src.id = $source_id
GROUP BY src.title;


-- 11. Concept support chain
-- Get sources supporting a concept
SELECT
    c.name AS concept,
    <-supports<-source.title AS supporting_sources,
    <-supports<-source.reliability AS reliability
FROM concept c
WHERE c.id = $concept_id;


-- 12. Citation depth analysis
-- Find sections and their source reliability distribution
SELECT
    s.id AS section,
    COUNT(->cites->source WHERE reliability = 'high') AS high_reliability,
    COUNT(->cites->source WHERE reliability = 'medium') AS medium_reliability,
    COUNT(->cites->source WHERE reliability = 'low') AS low_reliability,
    COUNT(->cites->source) AS total_citations
FROM section s
GROUP BY s.id
ORDER BY total_citations DESC;


-- ----------------------------------------------------------------------------
-- LOCATION AND SETTING PATTERNS
-- ----------------------------------------------------------------------------

-- 13. Location usage by sections
-- Find all sections set in a location
SELECT
    l.name AS location,
    <-located_in<-section.id AS sections,
    <-located_in<-section.sequence AS sequences
FROM location l
WHERE l.id = $location_id
ORDER BY sequences ASC;


-- 14. Character location tracking
-- Where has Anna been? (via sections)
SELECT DISTINCT
    c.name AS character,
    ->appears_in->section->located_in->location.name AS locations
FROM character c
WHERE c.id = character:anna;


-- 15. Location introduction verification
-- Check if location introduced before use
SELECT
    s.sequence AS use_sequence,
    l.name AS location,
    l.introduced AS was_introduced,
    (SELECT MIN(sequence) FROM section WHERE ->located_in->location.id = l.id) AS first_use
FROM section s->located_in->location l
WHERE l.introduced = false
ORDER BY s.sequence;


-- ----------------------------------------------------------------------------
-- TIMELINE AND EVENT PATTERNS
-- ----------------------------------------------------------------------------

-- 16. Event chain (chronological)
-- Get events in order via precedes relationships
SELECT
    e.name AS event,
    e.sequence,
    e.date,
    ->precedes->event.name AS next_event
FROM event e
ORDER BY e.sequence ASC;


-- 17. Event ancestry
-- Get all events leading up to a specific event
WITH RECURSIVE event_chain AS (
    -- Base case: the target event
    SELECT * FROM event WHERE id = $event_id
    UNION
    -- Recursive case: events that precede
    SELECT e.* FROM event e
    WHERE e->precedes->event IN event_chain
)
SELECT * FROM event_chain
ORDER BY sequence ASC;


-- 18. Event consequences
-- Get all events following a specific event
SELECT
    e1.name AS initial_event,
    ->precedes->event.name AS direct_consequence,
    ->precedes->event->precedes->event.name AS secondary_consequence
FROM event e1
WHERE e1.id = $event_id;


-- 19. Character event participation
-- Get all events a character participated in
SELECT
    c.name AS character,
    ->appears_in->section.id AS section,
    ->appears_in->section.sequence AS when_occurred
FROM character c
WHERE c.id = $character_id
ORDER BY when_occurred ASC;


-- ----------------------------------------------------------------------------
-- MULTI-HOP AND COMPLEX PATTERNS
-- ----------------------------------------------------------------------------

-- 20. Deep relationship exploration (3+ hops)
-- Find connection path between two characters
SELECT path::from::to(
    character:anna,
    character:erik,
    'knows'
) AS connection_path;


-- 21. Citation credibility chain
-- Trace claim → section → source → concept
SELECT
    s.id AS section,
    ->cites->source.title AS source,
    ->cites->source->supports->concept.name AS supports_concept,
    ->cites->source.reliability AS source_reliability
FROM section s
WHERE s.id = $section_id;


-- 22. Character knowledge graph
-- What does Anna know, and from where?
SELECT
    c.name AS character,
    ->appears_in->section->cites->source.title AS learned_from,
    ->appears_in->section->cites->source->supports->concept.name AS knows_about
FROM character c
WHERE c.id = character:anna;


-- 23. Conceptual relationship network
-- Map how concepts relate to each other
SELECT
    c1.name AS concept,
    ->related_to->concept.name AS directly_related,
    ->related_to->concept->related_to->concept.name AS indirectly_related
FROM concept c1
WHERE c1.id = $concept_id;


-- ----------------------------------------------------------------------------
-- GRAPH ANALYTICS PATTERNS
-- ----------------------------------------------------------------------------

-- 24. Degree centrality (character importance)
-- Find most connected characters
SELECT
    c.name,
    COUNT(->knows->character) AS outbound_connections,
    COUNT(<-knows<-character) AS inbound_connections,
    COUNT(->knows->character) + COUNT(<-knows<-character) AS total_connections
FROM character c
GROUP BY c.name
ORDER BY total_connections DESC;


-- 25. Source citation rank
-- Find most-cited sources
SELECT
    s.title,
    s.reliability,
    COUNT(<-cites<-section) AS times_cited
FROM source s
GROUP BY s.title, s.reliability
ORDER BY times_cited DESC;


-- 26. Location popularity
-- Find most-used locations
SELECT
    l.name,
    COUNT(<-located_in<-section) AS appearances
FROM location l
GROUP BY l.name
ORDER BY appearances DESC;


-- 27. Concept coverage
-- Find which concepts have most source support
SELECT
    c.name,
    COUNT(<-supports<-source) AS supporting_sources,
    COUNT(<-supports<-source WHERE reliability = 'high') AS high_quality_sources
FROM concept c
GROUP BY c.name
ORDER BY supporting_sources DESC;


-- ----------------------------------------------------------------------------
-- VALIDATION AND INTEGRITY PATTERNS
-- ----------------------------------------------------------------------------

-- 28. Orphaned entity detection
-- Find entities not connected to any sections
SELECT
    'character' AS entity_type,
    c.name AS entity_name
FROM character c
WHERE NOT EXISTS (SELECT * FROM c->appears_in->section)
UNION
SELECT
    'location' AS entity_type,
    l.name AS entity_name
FROM location l
WHERE NOT EXISTS (SELECT * FROM section->located_in WHERE out = l.id);


-- 29. Relationship symmetry check
-- Verify bidirectional relationships are symmetric
-- (e.g., precedes and follows should be inverses)
SELECT
    e1.name AS event1,
    e2.name AS event2,
    'Missing inverse relationship' AS issue
FROM event e1->precedes->event e2
WHERE NOT EXISTS (
    SELECT * FROM event e2->follows->event e1
);


-- 30. Circular relationship detection
-- Find circular dependencies (e.g., A knows B knows C knows A)
SELECT DISTINCT
    c1.name AS character1,
    c2.name AS character2,
    c3.name AS character3
FROM character c1->knows->character c2->knows->character c3->knows->character c1
WHERE c1.id != c2.id
  AND c2.id != c3.id
  AND c1.id != c3.id;


-- ----------------------------------------------------------------------------
-- HYBRID GRAPH + FILTER PATTERNS
-- ----------------------------------------------------------------------------

-- 31. Filtered character network
-- Get relationships only for living characters
SELECT
    c1.name AS character,
    ->knows->character.name AS knows
FROM character c1
WHERE c1.status = 'alive'
  AND ->knows->character.status = 'alive';


-- 32. Timeline-constrained relationships
-- Get relationships established before a certain point
SELECT
    c1.name AS character,
    ->knows->character.name AS knows
FROM character c1
WHERE c1.introduced_in->sequence < $cutoff_sequence
  AND ->knows->character.introduced_in->sequence < $cutoff_sequence;


-- 33. High-quality citation network
-- Only follow citations to high-reliability sources
SELECT
    s.id AS section,
    ->cites->source.title AS source
FROM section s
WHERE ->cites->source.reliability = 'high';


-- ----------------------------------------------------------------------------
-- USAGE NOTES
-- ----------------------------------------------------------------------------

-- Graph Operators:
-- ->  Outbound traversal (follow relationship)
-- <-  Inbound traversal (reverse relationship)
-- <-> Bidirectional traversal (both directions)

-- Best Practices:
-- 1. Use specific edge types (appears_in, knows, cites, etc.)
-- 2. Combine with WHERE filters to narrow results
-- 3. Use LIMIT for deep traversals to avoid excessive results
-- 4. Track sequence/created_at for temporal ordering
-- 5. Verify relationship symmetry where expected

-- Performance Tips:
-- 1. Index frequently-traversed fields
-- 2. Limit depth of multi-hop queries
-- 3. Filter early in the query chain
-- 4. Use EXISTS for existence checks rather than COUNT

-- Common Patterns:
-- - Character → Section: ->appears_in->section
-- - Section → Character: <-appears_in<-character
-- - Section → Source: ->cites->source
-- - Source → Concept: ->supports->concept
-- - Event → Event: ->precedes->event or <-follows<-event
-- - Character → Character: ->knows->character
