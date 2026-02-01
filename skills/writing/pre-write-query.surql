-- Pre-Write Query Templates
-- These queries gather context before writing a scene or section
-- Customize the parameters for each writing session

-- ============================================================================
-- FICTION PRE-WRITE QUERIES
-- ============================================================================

-- 1. CHARACTER STATE QUERY
-- Retrieves current state of characters in the scene
-- Parameters: character_ids (array of character IDs)

-- Get character details
SELECT
    id,
    name,
    current_location,
    emotional_state,
    physical_state,
    goals,
    fears,
    personality_traits,
    background
FROM character
WHERE id IN $character_ids;

-- Get character relationships relevant to scene
SELECT
    <-has_relationship<-character.name AS character_from,
    ->has_relationship->character.name AS character_to,
    relationship_type,
    status,
    description,
    emotional_valence
FROM relationship
WHERE (<-has_relationship<-character.id IN $character_ids)
   OR (->has_relationship->character.id IN $character_ids);

-- Get character knowledge up to this point
SELECT
    character.name AS character_name,
    knowledge.topic,
    knowledge.details,
    knowledge.source,
    knowledge.acquired_when
FROM character_knowledge
WHERE <-knows<-character.id IN $character_ids
  AND acquired_when <= $current_timeline_point
ORDER BY acquired_when DESC;


-- 2. LOCATION DETAILS QUERY
-- Retrieves setting information for the scene
-- Parameters: location_id

SELECT
    id,
    name,
    description,
    atmosphere,
    sensory_details,
    significant_objects,
    time_of_day,
    weather,
    season
FROM location
WHERE id = $location_id;

-- Get objects present at location
SELECT
    object.name,
    object.description,
    object.significance,
    object.current_state
FROM object
WHERE current_location = $location_id;


-- 3. TIMELINE CONTEXT QUERY
-- Retrieves events before and after current scene
-- Parameters: current_timestamp, range_before, range_after

-- Recent events
SELECT
    id,
    title,
    description,
    timestamp,
    <-participated_in<-character.name AS participants,
    ->occurred_at->location.name AS location,
    consequences
FROM event
WHERE timestamp >= ($current_timestamp - $range_before)
  AND timestamp < $current_timestamp
ORDER BY timestamp DESC;

-- Upcoming planned events (if characters know about them)
SELECT
    id,
    title,
    description,
    timestamp,
    <-participated_in<-character.name AS participants
FROM event
WHERE timestamp > $current_timestamp
  AND timestamp <= ($current_timestamp + $range_after)
  AND is_planned = true
ORDER BY timestamp ASC;


-- 4. ACTIVE PLOT THREADS QUERY
-- Retrieves unresolved plot elements
-- Parameters: none needed, gets all active threads

SELECT
    id,
    thread_name,
    description,
    status,
    introduced_in_chapter,
    last_mentioned_chapter,
    related_characters,
    urgency_level
FROM plot_thread
WHERE status IN ['active', 'escalating']
ORDER BY urgency_level DESC, introduced_in_chapter ASC;


-- 5. THEMATIC ELEMENTS QUERY
-- Retrieves themes to weave into scene
-- Parameters: chapter_id or section_id

SELECT
    theme.name,
    theme.description,
    theme.manifestations,
    theme.symbols
FROM theme
WHERE id IN (
    SELECT ->explores->theme.id
    FROM chapter
    WHERE id = $chapter_id
);


-- 6. SEMANTIC SEARCH FOR RELATED CONTENT
-- Finds similar scenes or content
-- Parameters: scene_description (string), limit (default 5)

SELECT
    id,
    content_type,
    title,
    summary,
    vector::similarity::cosine(embedding, $query_embedding) AS similarity
FROM (
    SELECT id, content_type, title, summary, embedding FROM manuscript_section
    UNION
    SELECT id, content_type, title, summary, embedding FROM note
    UNION
    SELECT id, 'outline' AS content_type, title, summary, embedding FROM outline
)
WHERE vector::similarity::cosine(embedding, $query_embedding) > 0.7
ORDER BY similarity DESC
LIMIT $limit ?? 5;


-- 7. PREVIOUS SCENE CONTEXT
-- Gets the immediately preceding scene for continuity
-- Parameters: current_chapter_number, current_scene_number

SELECT
    content,
    pov_character,
    ending_emotional_state,
    cliffhanger,
    time_elapsed
FROM manuscript_section
WHERE chapter_number = $current_chapter_number
  AND scene_number = ($current_scene_number - 1)
  AND content_type = 'scene';


-- 8. CHARACTER VOICE REFERENCE
-- Gets dialogue examples for voice consistency
-- Parameters: character_id, limit

SELECT
    dialogue_text,
    context,
    emotional_state,
    manuscript_section_id
FROM dialogue_sample
WHERE ->spoken_by->character.id = $character_id
ORDER BY created_at DESC
LIMIT $limit ?? 10;


-- ============================================================================
-- NONFICTION PRE-WRITE QUERIES
-- ============================================================================

-- 9. ARGUMENT CHAIN QUERY
-- Retrieves the logical flow of argument up to this section
-- Parameters: current_chapter_number

SELECT
    chapter_number,
    section_number,
    main_claim,
    supporting_evidence,
    conclusion
FROM manuscript_section
WHERE chapter_number < $current_chapter_number
  AND content_type = 'argument'
ORDER BY chapter_number ASC, section_number ASC;


-- 10. AVAILABLE SOURCES QUERY
-- Retrieves research sources relevant to topic
-- Parameters: topic_keywords (array of strings)

SELECT
    s.id,
    s.title,
    s.author,
    s.publication_year,
    s.source_type,
    s.citation_format,
    s.key_findings,
    s.credibility_rating
FROM source AS s
WHERE s.tags CONTAINSANY $topic_keywords
   OR s.abstract CONTAINS ANY $topic_keywords
ORDER BY s.credibility_rating DESC, s.publication_year DESC;


-- 11. PREVIOUSLY DEFINED TERMS
-- Gets terminology already defined to maintain consistency
-- Parameters: none needed

SELECT
    term,
    definition,
    first_used_in_chapter,
    usage_examples
FROM terminology
ORDER BY first_used_in_chapter ASC;


-- 12. EXAMPLES AND CASE STUDIES
-- Retrieves stored examples relevant to topic
-- Parameters: topic_keywords

SELECT
    id,
    title,
    description,
    category,
    demonstrates_concept,
    source_reference
FROM example
WHERE tags CONTAINSANY $topic_keywords
   OR demonstrates_concept CONTAINS ANY $topic_keywords
ORDER BY relevance_score DESC;


-- 13. COUNTERARGUMENTS TO ADDRESS
-- Gets opposing viewpoints that should be acknowledged
-- Parameters: main_claim

SELECT
    id,
    counterargument,
    source,
    strength_level,
    rebuttal_strategy
FROM counterargument
WHERE related_to_claim = $main_claim
   OR topic IN $topic_keywords
ORDER BY strength_level DESC;


-- 14. CHAPTER LEARNING OBJECTIVES
-- Retrieves what reader should know by end of chapter
-- Parameters: chapter_id

SELECT
    objective,
    prerequisite_knowledge,
    assessment_criteria
FROM learning_objective
WHERE ->belongs_to->chapter.id = $chapter_id
ORDER BY sequence_number ASC;


-- ============================================================================
-- UNIVERSAL PRE-WRITE QUERIES
-- ============================================================================

-- 15. RECENT WRITING SAMPLES
-- Gets recent prose for voice consistency
-- Parameters: limit, content_type_filter

SELECT
    content,
    created_at,
    word_count,
    tone_notes
FROM manuscript_section
WHERE content_type IN $content_type_filter
ORDER BY created_at DESC
LIMIT $limit ?? 3;


-- 16. OUTSTANDING RESEARCH GAPS
-- Identifies knowledge gaps flagged during previous writing
-- Parameters: chapter_number

SELECT
    id,
    gap_description,
    importance_level,
    related_to_section,
    flagged_date,
    resolution_status
FROM knowledge_gap
WHERE related_chapter = $chapter_number
  AND resolution_status IN ['open', 'investigating']
ORDER BY importance_level DESC;


-- 17. CROSS-REFERENCE CHECK
-- Finds all mentions of specific element for consistency
-- Parameters: element_id, element_type

SELECT
    ms.chapter_number,
    ms.section_number,
    ms.title,
    ms.content_excerpt,
    ms.context_notes
FROM manuscript_section AS ms
WHERE ms.references_element CONTAINS $element_id
   OR ms.content CONTAINS $element_name
ORDER BY ms.chapter_number ASC, ms.section_number ASC;


-- 18. WORLD-BUILDING CONSISTENCY CHECK
-- Verifies established world details (fiction)
-- Parameters: world_element_type (magic_system, culture, technology, etc.)

SELECT
    id,
    name,
    description,
    rules_and_limitations,
    established_in_chapter,
    last_referenced_chapter,
    consistency_notes
FROM world_building_element
WHERE element_type = $world_element_type
ORDER BY established_in_chapter ASC;


-- 19. VOICE PROFILE RETRIEVAL
-- Gets the voice/style parameters for this project
-- Parameters: project_id

SELECT
    narrative_pov,
    tense,
    overall_tone,
    formality_level,
    avg_sentence_length,
    vocabulary_level,
    metaphor_frequency,
    dialogue_ratio,
    style_notes
FROM voice_profile
WHERE project_id = $project_id;


-- 20. COMPREHENSIVE PRE-WRITE BUNDLE (Fiction Scene)
-- Combines multiple queries for a complete picture
-- Parameters: character_ids, location_id, current_timestamp, chapter_id

-- This would typically be broken into multiple queries,
-- but shown here as a template for what to gather

-- Characters
LET $characters = (
    SELECT * FROM character WHERE id IN $character_ids
);

-- Relationships
LET $relationships = (
    SELECT * FROM relationship
    WHERE (<-has_relationship<-character.id IN $character_ids)
       OR (->has_relationship->character.id IN $character_ids)
);

-- Location
LET $location = (
    SELECT * FROM location WHERE id = $location_id
);

-- Recent events
LET $recent_events = (
    SELECT * FROM event
    WHERE timestamp < $current_timestamp
    ORDER BY timestamp DESC
    LIMIT 10
);

-- Active plot threads
LET $plot_threads = (
    SELECT * FROM plot_thread WHERE status IN ['active', 'escalating']
);

-- Themes
LET $themes = (
    SELECT theme.* FROM chapter->explores->theme
    WHERE chapter.id = $chapter_id
);

-- Return comprehensive bundle
RETURN {
    characters: $characters,
    relationships: $relationships,
    location: $location,
    recent_events: $recent_events,
    plot_threads: $plot_threads,
    themes: $themes
};


-- ============================================================================
-- USAGE NOTES
-- ============================================================================

-- Before writing a fiction scene:
-- 1. Run Character State Query for all POV and present characters
-- 2. Run Location Details Query for setting
-- 3. Run Timeline Context Query to understand what just happened
-- 4. Run Active Plot Threads Query to see what needs advancing
-- 5. Run Thematic Elements Query to weave themes
-- 6. Run Character Voice Reference for dialogue consistency
-- 7. Run Previous Scene Context for continuity

-- Before writing a nonfiction section:
-- 1. Run Argument Chain Query to understand logical flow
-- 2. Run Available Sources Query to gather citations
-- 3. Run Previously Defined Terms to maintain consistency
-- 4. Run Examples and Case Studies for illustrations
-- 5. Run Counterarguments to Address for balance
-- 6. Run Chapter Learning Objectives to stay focused

-- Universal pre-write steps:
-- 1. Run Recent Writing Samples for voice calibration
-- 2. Run Outstanding Research Gaps to resolve or flag
-- 3. Run Voice Profile Retrieval to refresh style parameters

-- After gathering this context, proceed with grounded writing
-- that honors all established canon and maintains consistency.
