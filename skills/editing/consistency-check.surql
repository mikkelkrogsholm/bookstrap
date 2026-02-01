-- ============================================================================
-- Consistency Check Queries for Editing
-- ============================================================================
-- These queries detect contradictions, timeline issues, character state
-- violations, and other consistency problems across the manuscript.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- CHARACTER STATE VIOLATIONS
-- ----------------------------------------------------------------------------

-- 1. Find characters appearing after death
-- Critical issue: Character marked as dead appears in later sections
SELECT
    s.id AS section_id,
    s.sequence AS section_sequence,
    c.name AS character_name,
    c.status AS character_status,
    (SELECT MIN(sequence) FROM event WHERE name ~ 'death.*' + c.name) AS death_sequence
FROM section s, character c
WHERE s->appears_in->c
  AND c.status = 'dead'
  AND s.sequence > (
      SELECT MIN(sequence) FROM event
      WHERE name ~ 'death.*' + c.name
      OR description ~ 'death.*' + c.name
  );


-- 2. Find character status inconsistencies
-- Characters who die but status not updated
SELECT
    c.id,
    c.name,
    c.status,
    e.name AS death_event,
    e.sequence AS death_sequence
FROM character c, event e
WHERE e.name ~ 'death.*' + c.name
  AND c.status != 'dead';


-- 3. Character appears before introduction
-- Characters mentioned before they're formally introduced
SELECT
    c.name,
    MIN(s.sequence) AS first_appearance,
    c.introduced_in->sequence AS introduction_sequence
FROM section s->appears_in->character c
WHERE c.introduced_in IS NOT NONE
GROUP BY c.name, c.introduced_in
HAVING MIN(s.sequence) < c.introduced_in->sequence;


-- ----------------------------------------------------------------------------
-- LOCATION ISSUES
-- ----------------------------------------------------------------------------

-- 4. Location used before introduction
-- Sections located in places not yet introduced
SELECT
    s.id AS section_id,
    s.sequence,
    l.name AS location_name,
    l.introduced
FROM section s->located_in->location l
WHERE l.introduced = false
ORDER BY s.sequence ASC;


-- 5. First mention of each location
-- Identify where each location first appears
SELECT
    l.name,
    MIN(s.sequence) AS first_mentioned,
    l.introduced
FROM section s->located_in->location l
GROUP BY l.name, l.introduced
ORDER BY first_mentioned ASC;


-- ----------------------------------------------------------------------------
-- TIMELINE VIOLATIONS
-- ----------------------------------------------------------------------------

-- 6. Event sequence vs date contradictions
-- Events where sequence order contradicts date order
SELECT
    e1.name AS earlier_by_sequence,
    e1.sequence AS sequence1,
    e1.date AS date1,
    e2.name AS later_by_sequence,
    e2.sequence AS sequence2,
    e2.date AS date2
FROM event e1, event e2
WHERE e1.sequence < e2.sequence
  AND e1.date > e2.date
  AND e1.date IS NOT NONE
  AND e2.date IS NOT NONE;


-- 7. Find orphaned events (no precedes/follows relationships)
-- Events that should be connected to timeline but aren't
SELECT
    e.id,
    e.name,
    e.sequence,
    count(->precedes) AS events_after,
    count(<-precedes) AS events_before
FROM event e
GROUP BY e.id, e.name, e.sequence
HAVING count(->precedes) = 0 AND count(<-precedes) = 0
ORDER BY e.sequence ASC;


-- 8. Verify timeline continuity
-- Check that event sequences are contiguous
SELECT
    e1.sequence AS seq,
    e1.name,
    (SELECT MIN(sequence) FROM event WHERE sequence > e1.sequence) AS next_seq,
    (SELECT MIN(sequence) FROM event WHERE sequence > e1.sequence) - e1.sequence AS gap
FROM event e1
WHERE (SELECT MIN(sequence) FROM event WHERE sequence > e1.sequence) - e1.sequence > 1
ORDER BY e1.sequence;


-- ----------------------------------------------------------------------------
-- CITATION COVERAGE
-- ----------------------------------------------------------------------------

-- 9. Sections with no citations
-- Sections that should have citations but don't
SELECT
    s.id,
    s.sequence,
    count(s->cites->source) AS citation_count,
    length(s.content) AS content_length
FROM section s
WHERE count(s->cites->source) = 0
  AND length(s.content) > 100  -- Skip very short sections
ORDER BY s.sequence ASC;


-- 10. Low citation density
-- Sections with very few citations relative to length
SELECT
    s.id,
    s.sequence,
    (SELECT word_count FROM chapter WHERE id = s.chapter) AS chapter_word_count,
    count(s->cites->source) AS citation_count,
    (SELECT word_count FROM chapter WHERE id = s.chapter) / count(s->cites->source) AS words_per_citation
FROM section s
WHERE count(s->cites->source) > 0
  AND (SELECT word_count FROM chapter WHERE id = s.chapter) / count(s->cites->source) > 500
ORDER BY words_per_citation DESC;


-- 11. Sources with low reliability
-- Find sections citing only low-reliability sources
SELECT
    s.id AS section_id,
    s.sequence,
    src.title AS source_title,
    src.reliability
FROM section s->cites->source src
WHERE src.reliability = 'low'
  AND NOT EXISTS (
      SELECT * FROM section s2->cites->source src2
      WHERE s2.id = s.id
        AND src2.reliability IN ['high', 'medium']
  )
ORDER BY s.sequence ASC;


-- ----------------------------------------------------------------------------
-- RELATIONSHIP GRAPH INTEGRITY
-- ----------------------------------------------------------------------------

-- 12. Orphaned entities
-- Characters, locations, events not connected to any section
SELECT 'character' AS type, name, id
FROM character
WHERE NOT EXISTS (SELECT * FROM section->appears_in WHERE out = character.id)
UNION
SELECT 'location' AS type, name, id
FROM location
WHERE NOT EXISTS (SELECT * FROM section->located_in WHERE out = location.id)
UNION
SELECT 'event' AS type, name, id
FROM event
WHERE NOT EXISTS (SELECT * FROM section WHERE id IN (
    SELECT id FROM event->precedes->event
    UNION
    SELECT id FROM event<-follows<-event
));


-- 13. Bidirectional relationship mismatches
-- Precedes without corresponding follows
SELECT
    e1.name AS event1,
    e2.name AS event2
FROM event e1->precedes->event e2
WHERE NOT EXISTS (
    SELECT * FROM event e2_check->follows->event e1_check
    WHERE e2_check.id = e2.id
      AND e1_check.id = e1.id
);


-- ----------------------------------------------------------------------------
-- CONTENT INTEGRITY
-- ----------------------------------------------------------------------------

-- 14. Missing embeddings
-- Records that should have embeddings but don't
SELECT 'section' AS type, id, sequence
FROM section
WHERE embedding IS NONE
UNION
SELECT 'source' AS type, id, title AS sequence
FROM source
WHERE embedding IS NONE
UNION
SELECT 'character' AS type, id, name AS sequence
FROM character
WHERE embedding IS NONE;


-- 15. Duplicate content detection
-- Find sections with suspiciously similar content
-- (Requires vector similarity query)
SELECT
    s1.id AS section1,
    s2.id AS section2,
    s1.sequence AS seq1,
    s2.sequence AS seq2,
    vector::similarity::cosine(s1.embedding, s2.embedding) AS similarity
FROM section s1, section s2
WHERE s1.id != s2.id
  AND vector::similarity::cosine(s1.embedding, s2.embedding) > 0.95
ORDER BY similarity DESC;


-- ----------------------------------------------------------------------------
-- KNOWLEDGE GAP TRACKING
-- ----------------------------------------------------------------------------

-- 16. Unresolved knowledge gaps
-- Gaps that were flagged but never resolved
SELECT
    kg.id,
    kg.question,
    kg.context,
    kg.created_at,
    kg.resolved,
    kg.resolved_by
FROM knowledge_gap kg
WHERE kg.resolved = false
ORDER BY kg.created_at ASC;


-- 17. Gaps flagged during writing that block sections
-- Knowledge gaps preventing progress
SELECT
    kg.question,
    kg.context,
    count(s.id) AS blocked_sections
FROM knowledge_gap kg
WHERE kg.resolved = false
  AND EXISTS (
      SELECT * FROM section s
      WHERE s.content ~ kg.question
        AND s.status IN ['draft', 'in_progress']
  )
GROUP BY kg.question, kg.context;


-- ----------------------------------------------------------------------------
-- CROSS-REFERENCE VERIFICATION
-- ----------------------------------------------------------------------------

-- 18. Character name spelling variations
-- Detect potential typos or inconsistent character naming
SELECT
    name,
    count(*) AS occurrences,
    array_agg(DISTINCT id) AS character_ids
FROM character
GROUP BY name
HAVING count(*) > 1;


-- 19. Location name variations
-- Detect potential location naming inconsistencies
SELECT
    name,
    count(*) AS occurrences,
    array_agg(DISTINCT id) AS location_ids
FROM location
GROUP BY name
HAVING count(*) > 1;


-- ----------------------------------------------------------------------------
-- COMPREHENSIVE CONSISTENCY REPORT
-- ----------------------------------------------------------------------------

-- 20. Generate full consistency report
-- Combines multiple checks into single report
LET $dead_characters = (
    SELECT count() FROM section s, character c
    WHERE s->appears_in->c
      AND c.status = 'dead'
      AND s.sequence > (
          SELECT MIN(sequence) FROM event
          WHERE name ~ 'death.*' + c.name
      )
);

LET $unintroduced_locations = (
    SELECT count() FROM section s->located_in->location l
    WHERE l.introduced = false
);

LET $timeline_violations = (
    SELECT count() FROM event e1, event e2
    WHERE e1.sequence < e2.sequence
      AND e1.date > e2.date
);

LET $uncited_sections = (
    SELECT count() FROM section s
    WHERE count(s->cites->source) = 0
      AND length(s.content) > 100
);

LET $unresolved_gaps = (
    SELECT count() FROM knowledge_gap
    WHERE resolved = false
);

RETURN {
    dead_character_violations: $dead_characters,
    unintroduced_location_uses: $unintroduced_locations,
    timeline_contradictions: $timeline_violations,
    uncited_sections: $uncited_sections,
    unresolved_knowledge_gaps: $unresolved_gaps,
    total_critical_issues: $dead_characters + $timeline_violations,
    total_high_issues: $unintroduced_locations + $uncited_sections,
    total_medium_issues: $unresolved_gaps
};


-- ----------------------------------------------------------------------------
-- USAGE NOTES
-- ----------------------------------------------------------------------------

-- Run these queries during editing passes to detect consistency issues:
--
-- Critical Issues (must fix):
-- - Dead character violations (Query 1)
-- - Timeline contradictions (Query 6)
-- - Missing embeddings (Query 14)
--
-- High Priority Issues (should fix):
-- - Location introduction violations (Query 4)
-- - Low citation coverage (Query 9, 10)
-- - Character status inconsistencies (Query 2)
--
-- Medium Priority Issues (review):
-- - Orphaned entities (Query 12)
-- - Unresolved knowledge gaps (Query 16)
-- - Duplicate content (Query 15)
--
-- Run Query 20 for comprehensive overview before marking manuscript complete.
