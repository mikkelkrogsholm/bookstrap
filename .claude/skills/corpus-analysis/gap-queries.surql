-- gap-queries.surql
-- Knowledge gap detection query patterns for Bookstrap corpus analysis

-- =============================================================================
-- BRD REQUIREMENT COVERAGE ANALYSIS
-- =============================================================================

-- Find BRD topics/requirements with no supporting sources
-- Usage: Identifies what needs research
DEFINE QUERY brd_uncovered_requirements
AS
  SELECT
    brd_section.title as requirement,
    brd_section.description,
    brd_section.chapter,
    count(<-cites<-source) as source_count
  FROM brd_section
  WHERE count(<-cites<-source) = 0
  ORDER BY chapter, sequence;

-- Find BRD concepts with single-source support (risky)
DEFINE QUERY brd_single_source_requirements
AS
  SELECT
    brd_section.title as requirement,
    count(<-cites<-source) as source_count,
    <-cites<-source.title as sources
  FROM brd_section
  WHERE count(<-cites<-source) = 1
  ORDER BY chapter, sequence;


-- =============================================================================
-- ENTITY MENTION FREQUENCY ANALYSIS
-- =============================================================================

-- Characters mentioned in BRD but missing from corpus
DEFINE QUERY missing_characters
AS
  SELECT
    name,
    description,
    count(<-appears_in<-section) as appearances,
    count(<-supports<-source) as source_mentions
  FROM character
  WHERE count(<-supports<-source) = 0
  ORDER BY name;

-- Locations mentioned but never used in sections
DEFINE QUERY unused_locations
AS
  SELECT
    name,
    description,
    introduced,
    count(<-located_in<-section) as usage_count
  FROM location
  WHERE count(<-located_in<-section) = 0
  ORDER BY name;

-- Events without source support
DEFINE QUERY unsupported_events
AS
  SELECT
    name,
    description,
    date,
    sequence,
    count(<-supports<-source) as source_count
  FROM event
  WHERE count(<-supports<-source) = 0
  ORDER BY sequence;

-- Concepts with low mention frequency (< 2 sources)
DEFINE QUERY sparse_concepts
AS
  SELECT
    name,
    description,
    count(<-supports<-source) as source_count,
    <-supports<-source.reliability as source_reliability
  FROM concept
  WHERE count(<-supports<-source) < 2
  ORDER BY source_count ASC, name;


-- =============================================================================
-- SOURCE COVERAGE BY TOPIC ANALYSIS
-- =============================================================================

-- Topic coverage distribution (which topics have most/least sources)
DEFINE QUERY topic_source_distribution
AS
  SELECT
    concept.name as topic,
    count(<-supports<-source) as source_count,
    array::group(<-supports<-source.reliability) as reliability_breakdown
  FROM concept
  GROUP BY concept.name
  ORDER BY source_count DESC;

-- Chapters with weak source coverage
DEFINE QUERY chapters_needing_sources
AS
  SELECT
    chapter,
    count() as section_count,
    count(->cites->source) as citation_count,
    math::floor(count(->cites->source) / count()) as avg_citations_per_section
  FROM section
  GROUP BY chapter
  HAVING avg_citations_per_section < 2
  ORDER BY avg_citations_per_section ASC;

-- Sources covering multiple topics (high-value sources)
DEFINE QUERY high_value_sources
AS
  SELECT
    source.title,
    source.reliability,
    count(->supports->concept) as topics_covered,
    array::group(->supports->concept.name) as topics
  FROM source
  WHERE count(->supports->concept) >= 3
  ORDER BY topics_covered DESC;


-- =============================================================================
-- TIMELINE COVERAGE GAPS
-- =============================================================================

-- Events without dates (temporal uncertainty)
DEFINE QUERY events_without_dates
AS
  SELECT
    name,
    description,
    sequence,
    count(<-supports<-source) as source_count
  FROM event
  WHERE date IS NONE
  ORDER BY sequence;

-- Sequence gaps in timeline (missing events)
DEFINE QUERY timeline_sequence_gaps
AS
  SELECT
    sequence,
    name,
    date,
    count(->precedes->event) as next_events,
    count(<-precedes<-event) as prev_events
  FROM event
  WHERE count(->precedes->event) = 0
    AND count(<-precedes<-event) = 0
  ORDER BY sequence;

-- Date conflicts (events with overlapping or contradictory dates)
DEFINE QUERY date_conflicts
AS
  SELECT
    e1.name as event1,
    e1.date as date1,
    e2.name as event2,
    e2.date as date2,
    e1.sequence as seq1,
    e2.sequence as seq2
  FROM event as e1, event as e2
  WHERE e1.sequence < e2.sequence
    AND e1.date > e2.date
  ORDER BY e1.sequence;


-- =============================================================================
-- RELATIONSHIP DENSITY ANALYSIS
-- =============================================================================

-- Characters with no relationships (isolated)
DEFINE QUERY isolated_characters
AS
  SELECT
    name,
    description,
    count(->knows->character) as outgoing_relationships,
    count(<-knows<-character) as incoming_relationships
  FROM character
  WHERE count(->knows->character) = 0
    AND count(<-knows<-character) = 0
  ORDER BY name;

-- Concepts with no cross-references
DEFINE QUERY isolated_concepts
AS
  SELECT
    name,
    description,
    count(->related_to->concept) as related_count
  FROM concept
  WHERE count(->related_to->concept) = 0
  ORDER BY count(<-supports<-source) DESC;

-- Locations never appearing in events
DEFINE QUERY locations_without_events
AS
  SELECT
    location.name,
    location.description,
    count(<-takes_place_in<-event) as event_count
  FROM location
  WHERE count(<-takes_place_in<-event) = 0
  ORDER BY location.name;


-- =============================================================================
-- UNCOVERED BRD TOPICS IDENTIFICATION
-- =============================================================================

-- BRD sections with zero corpus representation
DEFINE QUERY zero_coverage_brd_sections
AS
  SELECT
    title,
    description,
    chapter,
    sequence,
    count(->cites->source) as source_count,
    count(->mentions->character) as character_count,
    count(->mentions->concept) as concept_count
  FROM brd_section
  WHERE count(->cites->source) = 0
    AND count(->mentions->character) = 0
    AND count(->mentions->concept) = 0
  ORDER BY chapter, sequence;

-- Critical BRD topics (flagged as important) without coverage
DEFINE QUERY critical_uncovered_topics
AS
  SELECT
    title,
    description,
    importance,
    chapter,
    count(->cites->source) as source_count
  FROM brd_section
  WHERE importance IN ['high', 'critical']
    AND count(->cites->source) < 2
  ORDER BY importance DESC, chapter;


-- =============================================================================
-- GAP SEVERITY SCORING
-- =============================================================================

-- Comprehensive gap severity analysis
-- Severity factors:
-- - Number of affected sections (weight: 3)
-- - BRD importance level (weight: 2)
-- - Source count (weight: 1)
-- - Timeline criticality (weight: 2)
DEFINE QUERY gap_severity_scores
AS
  SELECT
    concept.name as topic,
    concept.description,
    count(<-mentions<-brd_section) as affected_sections,
    count(<-supports<-source) as source_count,
    array::group(<-mentions<-brd_section.importance) as importance_levels,
    (
      (count(<-mentions<-brd_section) * 3) +
      (array::len(array::filter(<-mentions<-brd_section.importance, $val = 'high' OR $val = 'critical')) * 2) -
      (count(<-supports<-source) * 1)
    ) as severity_score
  FROM concept
  WHERE count(<-supports<-source) < 3
  ORDER BY severity_score DESC;

-- Knowledge gaps ranked by priority
DEFINE QUERY ranked_knowledge_gaps
AS
  SELECT
    question,
    context,
    created_at,
    resolved,
    priority,
    count(<-blocks<-brd_section) as sections_blocked
  FROM knowledge_gap
  WHERE resolved = false
  ORDER BY
    CASE priority
      WHEN 'critical' THEN 4
      WHEN 'high' THEN 3
      WHEN 'medium' THEN 2
      ELSE 1
    END DESC,
    sections_blocked DESC,
    created_at ASC;


-- =============================================================================
-- COMPOSITE GAP DETECTION QUERIES
-- =============================================================================

-- Full gap analysis report (run this for comprehensive overview)
DEFINE QUERY comprehensive_gap_analysis
AS
  LET $uncovered_brd = (SELECT count() FROM brd_section WHERE count(->cites->source) = 0)[0].count;
  LET $single_source = (SELECT count() FROM brd_section WHERE count(->cites->source) = 1)[0].count;
  LET $missing_chars = (SELECT count() FROM character WHERE count(<-supports<-source) = 0)[0].count;
  LET $missing_events = (SELECT count() FROM event WHERE date IS NONE)[0].count;
  LET $isolated_chars = (SELECT count() FROM character WHERE count(->knows->character) = 0)[0].count;
  LET $open_gaps = (SELECT count() FROM knowledge_gap WHERE resolved = false)[0].count;

  RETURN {
    summary: {
      uncovered_brd_sections: $uncovered_brd,
      single_source_brd_sections: $single_source,
      missing_character_sources: $missing_chars,
      events_without_dates: $missing_events,
      isolated_characters: $isolated_chars,
      unresolved_knowledge_gaps: $open_gaps
    },
    critical_gaps: (
      SELECT question, context, priority, count(<-blocks<-brd_section) as blocking
      FROM knowledge_gap
      WHERE resolved = false AND priority IN ['critical', 'high']
      ORDER BY priority DESC, blocking DESC
      LIMIT 10
    ),
    weak_brd_sections: (
      SELECT title, chapter, count(->cites->source) as sources
      FROM brd_section
      WHERE count(->cites->source) < 2
      ORDER BY sources ASC, chapter
      LIMIT 10
    )
  };


-- =============================================================================
-- HELPER QUERIES FOR GAP RESOLUTION TRACKING
-- =============================================================================

-- Recently resolved gaps (for progress tracking)
DEFINE QUERY recently_resolved_gaps
AS
  SELECT
    question,
    context,
    resolved,
    resolved_at,
    resolved_by.title as resolved_by_source,
    priority
  FROM knowledge_gap
  WHERE resolved = true
    AND resolved_at > time::now() - 7d
  ORDER BY resolved_at DESC;

-- Gaps by research category
DEFINE QUERY gaps_by_category
AS
  SELECT
    category,
    count() as gap_count,
    array::group(priority) as priority_breakdown
  FROM knowledge_gap
  WHERE resolved = false
  GROUP BY category
  ORDER BY gap_count DESC;
