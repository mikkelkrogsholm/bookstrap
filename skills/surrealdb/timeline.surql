-- ============================================================================
-- Timeline Query Patterns
-- ============================================================================
-- Patterns for querying temporal sequences, chronological order, and
-- date-based operations in the Bookstrap database.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- BASIC TIMELINE QUERIES
-- ----------------------------------------------------------------------------

-- 1. Events in chronological order
-- Get all events ordered by sequence
SELECT
    id,
    name,
    description,
    sequence,
    date
FROM event
ORDER BY sequence ASC;


-- 2. Events before a specific point
-- Get context: what happened before current scene?
SELECT * FROM event
WHERE sequence < $current_sequence
ORDER BY sequence DESC
LIMIT 10;


-- 3. Events after a specific point
-- Get upcoming events (if planning ahead)
SELECT * FROM event
WHERE sequence > $current_sequence
ORDER BY sequence ASC
LIMIT 5;


-- 4. Events in date range
-- Get events within a specific time period
SELECT * FROM event
WHERE date >= $start_date
  AND date <= $end_date
ORDER BY date ASC;


-- ----------------------------------------------------------------------------
-- SECTION TIMELINE QUERIES
-- ----------------------------------------------------------------------------

-- 5. Sections in manuscript order
-- Get sections in the order they appear
SELECT
    s.id,
    s.chapter,
    s.sequence,
    s.content
FROM section s
ORDER BY s.chapter->sequence ASC, s.sequence ASC;


-- 6. Recent sections (context window)
-- Get N most recent sections before current
SELECT * FROM section
WHERE sequence < $current_sequence
ORDER BY sequence DESC
LIMIT $context_size;


-- 7. Sections in chapter order
-- Get all sections for a chapter in order
SELECT * FROM section
WHERE chapter = $chapter_id
ORDER BY sequence ASC;


-- 8. Next section to write
-- Find the next sequential gap in sections
SELECT
    MIN(sequence) + 1 AS next_sequence
FROM section
WHERE NOT EXISTS (
    SELECT * FROM section s2
    WHERE s2.sequence = section.sequence + 1
);


-- ----------------------------------------------------------------------------
-- CHARACTER TIMELINE TRACKING
-- ----------------------------------------------------------------------------

-- 9. Character appearances in order
-- Track when a character appears throughout the story
SELECT
    c.name AS character,
    s.sequence AS appearance_sequence,
    s.id AS section
FROM character c->appears_in->section s
WHERE c.id = $character_id
ORDER BY s.sequence ASC;


-- 10. Character status timeline
-- When did character die/change status?
SELECT
    c.name,
    c.status,
    MIN(e.sequence) AS status_change_sequence,
    e.name AS status_change_event
FROM character c, event e
WHERE e.name ~ c.name
  AND e.description ~ 'death|died|killed'
GROUP BY c.name, c.status, e.name;


-- 11. Character introduction tracking
-- Order of character introductions
SELECT
    c.name,
    c.introduced_in->sequence AS intro_sequence,
    c.introduced_in->chapter->sequence AS intro_chapter
FROM character c
WHERE c.introduced_in IS NOT NONE
ORDER BY intro_sequence ASC;


-- 12. Character knowledge acquisition timeline
-- When did Anna learn about X?
SELECT
    c.name AS character,
    s.sequence AS when_learned,
    src.title AS learned_from
FROM character c->appears_in->section s->cites->source src
WHERE c.id = $character_id
  AND s.content ~ $topic_keyword
ORDER BY s.sequence ASC;


-- ----------------------------------------------------------------------------
-- EVENT SEQUENCE PATTERNS
-- ----------------------------------------------------------------------------

-- 13. Event chain with gaps
-- Find gaps in event sequence
SELECT
    e1.sequence AS current_seq,
    e1.name AS current_event,
    (SELECT MIN(sequence) FROM event WHERE sequence > e1.sequence) AS next_seq,
    (SELECT MIN(sequence) FROM event WHERE sequence > e1.sequence) - e1.sequence AS gap
FROM event e1
WHERE (SELECT MIN(sequence) FROM event WHERE sequence > e1.sequence) - e1.sequence > 1
ORDER BY e1.sequence;


-- 14. Event duration calculation
-- Calculate time between events
SELECT
    e1.name AS event_start,
    e2.name AS event_end,
    e1.date AS start_date,
    e2.date AS end_date,
    time::diff(e1.date, e2.date) AS duration
FROM event e1, event e2
WHERE e1.sequence < e2.sequence
  AND e1.date IS NOT NONE
  AND e2.date IS NOT NONE
ORDER BY e1.sequence;


-- 15. Concurrent events
-- Find events happening at the same time
SELECT
    e1.name AS event1,
    e2.name AS event2,
    e1.date AS simultaneous_date
FROM event e1, event e2
WHERE e1.id != e2.id
  AND e1.date = e2.date
ORDER BY e1.date;


-- 16. Event density analysis
-- Find time periods with many events
SELECT
    date_trunc('day', date) AS day,
    COUNT(*) AS event_count
FROM event
WHERE date IS NOT NONE
GROUP BY day
ORDER BY event_count DESC;


-- ----------------------------------------------------------------------------
-- TIMELINE CONSISTENCY CHECKS
-- ----------------------------------------------------------------------------

-- 17. Sequence vs. date contradictions
-- Events where sequence contradicts date
SELECT
    e1.name AS earlier_by_sequence,
    e1.sequence AS seq1,
    e1.date AS date1,
    e2.name AS later_by_sequence,
    e2.sequence AS seq2,
    e2.date AS date2
FROM event e1, event e2
WHERE e1.sequence < e2.sequence
  AND e1.date > e2.date
  AND e1.date IS NOT NONE
  AND e2.date IS NOT NONE;


-- 18. Character appears before introduction
-- Timeline violation: character used before introduced
SELECT
    c.name AS character,
    MIN(s.sequence) AS first_appearance,
    c.introduced_in->sequence AS introduction_sequence
FROM character c->appears_in->section s
WHERE c.introduced_in IS NOT NONE
GROUP BY c.name, c.introduced_in
HAVING MIN(s.sequence) < c.introduced_in->sequence;


-- 19. Dead character appears
-- Character appears after death event
SELECT
    c.name AS character,
    s.sequence AS appearance_sequence,
    (SELECT MIN(sequence) FROM event WHERE name ~ 'death.*' + c.name) AS death_sequence
FROM character c->appears_in->section s
WHERE c.status = 'dead'
  AND s.sequence > (
      SELECT MIN(sequence) FROM event WHERE name ~ 'death.*' + c.name
  );


-- 20. Location used before introduction
-- Location appears before being introduced
SELECT
    l.name AS location,
    MIN(s.sequence) AS first_use,
    l.introduced AS was_introduced
FROM location l<-located_in<-section s
WHERE l.introduced = false
GROUP BY l.name, l.introduced
ORDER BY first_use ASC;


-- ----------------------------------------------------------------------------
-- SOURCE TIMELINE TRACKING
-- ----------------------------------------------------------------------------

-- 21. Source ingestion timeline
-- When were sources added?
SELECT
    title,
    source_type,
    reliability,
    ingested_at,
    ingested_during
FROM source
ORDER BY ingested_at ASC;


-- 22. Research gaps over time
-- When were gaps identified and resolved?
SELECT
    question,
    created_at AS identified,
    resolved,
    (SELECT ingested_at FROM source WHERE id = knowledge_gap.resolved_by) AS resolved_at,
    time::diff(created_at, (SELECT ingested_at FROM source WHERE id = knowledge_gap.resolved_by)) AS time_to_resolve
FROM knowledge_gap
ORDER BY created_at ASC;


-- 23. Citation timeline
-- When were sources first cited?
SELECT
    src.title,
    MIN(s.sequence) AS first_cited_in_sequence,
    COUNT(DISTINCT s.id) AS times_cited
FROM source src<-cites<-section s
GROUP BY src.title
ORDER BY first_cited_in_sequence ASC;


-- ----------------------------------------------------------------------------
-- CHAPTER AND SECTION TIMELINE
-- ----------------------------------------------------------------------------

-- 24. Chapter completion timeline
-- Track manuscript progress
SELECT
    c.sequence,
    c.status,
    c.created_at,
    c.updated_at,
    time::diff(c.created_at, c.updated_at) AS time_to_complete
FROM chapter c
ORDER BY c.sequence ASC;


-- 25. Writing velocity
-- Sections completed per day/week
SELECT
    date_trunc('week', created_at) AS week,
    COUNT(*) AS sections_written,
    SUM(word_count) AS words_written
FROM section
GROUP BY week
ORDER BY week DESC;


-- 26. Most recent edits
-- What changed recently?
SELECT
    'section' AS type,
    id,
    updated_at,
    time::diff(updated_at, time::now()) AS ago
FROM section
ORDER BY updated_at DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- TEMPORAL RANGE QUERIES
-- ----------------------------------------------------------------------------

-- 27. Events in last N days (in-story time)
-- Get recent narrative events
SELECT * FROM event
WHERE date >= $reference_date - $days_back
  AND date <= $reference_date
ORDER BY date DESC;


-- 28. Character activity in time range
-- Where was Anna between these dates?
SELECT
    c.name,
    s.id AS section,
    s->located_in->location.name AS location,
    e.date AS when_event
FROM character c->appears_in->section s, event e
WHERE c.id = $character_id
  AND e.date >= $start_date
  AND e.date <= $end_date
ORDER BY e.date ASC;


-- 29. Source publication date filtering
-- Get sources from specific time period
SELECT * FROM source
WHERE date >= $start_year
  AND date <= $end_year
ORDER BY date ASC;


-- ----------------------------------------------------------------------------
-- FUTURE EVENT PLANNING
-- ----------------------------------------------------------------------------

-- 30. Planned future events
-- Events scheduled but not yet written
SELECT
    e.name,
    e.sequence,
    e.date,
    EXISTS (SELECT * FROM section WHERE sequence >= e.sequence) AS already_written
FROM event e
WHERE e.sequence > (SELECT MAX(sequence) FROM section)
ORDER BY e.sequence ASC;


-- 31. Upcoming plot points
-- What needs to happen next?
SELECT
    e.name AS event,
    e.sequence,
    e.date,
    e.description
FROM event e
WHERE e.sequence > $current_sequence
  AND e.sequence <= $current_sequence + 5
ORDER BY e.sequence ASC;


-- ----------------------------------------------------------------------------
-- CHRONOLOGICAL GAPS AND DENSITY
-- ----------------------------------------------------------------------------

-- 32. Find timeline gaps
-- Periods with no events (potential plot holes)
SELECT
    e1.date AS gap_start,
    (SELECT MIN(date) FROM event WHERE date > e1.date) AS gap_end,
    time::diff(e1.date, (SELECT MIN(date) FROM event WHERE date > e1.date)) AS gap_duration
FROM event e1
WHERE time::diff(e1.date, (SELECT MIN(date) FROM event WHERE date > e1.date)) > $min_gap_days
ORDER BY gap_duration DESC;


-- 33. Event clustering
-- Find time periods with high event density
SELECT
    date_trunc('week', date) AS week,
    COUNT(*) AS event_count,
    array_agg(name) AS events
FROM event
WHERE date IS NOT NONE
GROUP BY week
HAVING event_count >= $density_threshold
ORDER BY week ASC;


-- ----------------------------------------------------------------------------
-- HYBRID TIMELINE + OTHER QUERIES
-- ----------------------------------------------------------------------------

-- 34. Timeline + semantic search
-- Find similar sections before current point
SELECT
    s.*,
    vector::similarity::cosine(s.embedding, $query_vector) AS similarity
FROM section s
WHERE s.sequence < $current_sequence
  AND vector::similarity::cosine(s.embedding, $query_vector) > 0.7
ORDER BY similarity DESC, s.sequence DESC
LIMIT 5;


-- 35. Timeline + graph traversal
-- Get Anna's appearances in chronological order with locations
SELECT
    c.name AS character,
    s.sequence AS when,
    s->located_in->location.name AS where
FROM character c->appears_in->section s
WHERE c.id = $character_id
  AND s.sequence < $current_sequence
ORDER BY s.sequence ASC;


-- 36. Timeline + citation chain
-- Track source usage over time
SELECT
    s.sequence,
    s.id AS section,
    ->cites->source.title AS sources,
    ->cites->source.reliability AS reliability
FROM section s
WHERE s.sequence >= $start_seq
  AND s.sequence <= $end_seq
ORDER BY s.sequence ASC;


-- ----------------------------------------------------------------------------
-- USAGE NOTES
-- ----------------------------------------------------------------------------

-- Sequence Fields:
-- - event.sequence: Narrative order (1, 2, 3, ...)
-- - section.sequence: Section order within chapter
-- - chapter.sequence: Chapter order in book

-- Date Fields:
-- - event.date: When event occurs in narrative (datetime)
-- - source.ingested_at: When source added to database (datetime)
-- - chapter.created_at: When chapter record created (datetime)
-- - chapter.updated_at: When chapter last modified (datetime)

-- Best Practices:
-- 1. Use sequence for narrative order (doesn't change)
-- 2. Use date for actual in-story chronology
-- 3. Verify sequence and date consistency
-- 4. Track created_at/updated_at for debugging
-- 5. Use time::diff for duration calculations

-- Time Functions:
-- - time::now(): Current timestamp
-- - time::diff(date1, date2): Duration between dates
-- - date_trunc('day'|'week'|'month', date): Truncate to period

-- Performance Tips:
-- 1. Index sequence fields for fast ordering
-- 2. Use LIMIT for large result sets
-- 3. Combine timeline filters with other constraints
-- 4. Cache current_sequence to avoid repeated queries
