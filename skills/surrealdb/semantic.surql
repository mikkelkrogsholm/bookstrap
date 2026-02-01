-- ============================================================================
-- Semantic Search Query Patterns
-- ============================================================================
-- Vector search query patterns for finding semantically similar content
-- using SurrealDB's native vector support with MTREE indexes.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- BASIC SEMANTIC SEARCH
-- ----------------------------------------------------------------------------

-- 1. Simple k-nearest neighbors (kNN) search
-- Find the k most similar sections to a query embedding
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM section
WHERE vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC
LIMIT 5;


-- 2. Semantic search with minimum similarity threshold
-- Only return results above a quality threshold
SELECT
    id,
    content,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM section
WHERE vector::similarity::cosine(embedding, $query_vector) > $min_similarity
ORDER BY similarity DESC;


-- 3. Search across multiple content types
-- Find similar content in sections, sources, or notes
SELECT
    id,
    content_type,
    content,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM (
    SELECT id, 'section' AS content_type, content, embedding FROM section
    UNION
    SELECT id, 'source' AS content_type, content, embedding FROM source
)
WHERE vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- FILTERED SEMANTIC SEARCH
-- ----------------------------------------------------------------------------

-- 4. Semantic search within specific chapter
-- Find similar content but only in current chapter
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM section
WHERE chapter = $chapter_id
  AND vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC
LIMIT 5;


-- 5. Semantic search with timeline constraint
-- Find similar content that occurred before current point
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM section
WHERE sequence < $current_sequence
  AND vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC
LIMIT 5;


-- 6. Semantic search for highly reliable sources
-- Find similar research sources with high reliability
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM source
WHERE reliability = 'high'
  AND vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- CHARACTER AND ENTITY SEMANTIC SEARCH
-- ----------------------------------------------------------------------------

-- 7. Find similar characters by description
-- Useful for avoiding duplicate characters or finding related ones
SELECT
    name,
    description,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM character
WHERE vector::similarity::cosine(embedding, $query_vector) > 0.8
ORDER BY similarity DESC
LIMIT 5;


-- 8. Find locations semantically similar to a description
-- Helps ensure location consistency
SELECT
    name,
    description,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM location
WHERE vector::similarity::cosine(embedding, $query_vector) > 0.75
ORDER BY similarity DESC;


-- 9. Find related concepts
-- Discover thematically connected ideas
SELECT
    name,
    description,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM concept
WHERE vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- COMBINED SEMANTIC + METADATA SEARCH
-- ----------------------------------------------------------------------------

-- 10. Semantic search with status filter
-- Find similar chapters that are complete
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM chapter
WHERE status = 'complete'
  AND vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC;


-- 11. Semantic search with word count constraint
-- Find similar sections of comparable length
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity,
    word_count
FROM chapter
WHERE word_count BETWEEN $min_words AND $max_words
  AND vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC
LIMIT 5;


-- 12. Temporal semantic search
-- Find similar content from recent ingestion
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity,
    ingested_at
FROM source
WHERE ingested_at >= $cutoff_date
  AND vector::similarity::cosine(embedding, $query_vector) > 0.7
ORDER BY similarity DESC, ingested_at DESC;


-- ----------------------------------------------------------------------------
-- DIVERSITY AND VARIETY PATTERNS
-- ----------------------------------------------------------------------------

-- 13. Maximum diversity search
-- Get diverse results rather than highly similar ones
-- (Useful for brainstorming or exploration)
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM section
WHERE vector::similarity::cosine(embedding, $query_vector) > 0.5
  AND vector::similarity::cosine(embedding, $query_vector) < 0.85
ORDER BY similarity DESC
LIMIT 10;


-- 14. Anti-similarity search
-- Find content that is least similar (for contrast or variety)
SELECT
    *,
    vector::similarity::cosine(embedding, $query_vector) AS similarity
FROM section
ORDER BY similarity ASC
LIMIT 5;


-- ----------------------------------------------------------------------------
-- AGGREGATE AND ANALYTICAL PATTERNS
-- ----------------------------------------------------------------------------

-- 15. Average similarity by chapter
-- Assess which chapters cover a topic most
SELECT
    chapter.id,
    chapter.sequence,
    AVG(vector::similarity::cosine(section.embedding, $query_vector)) AS avg_similarity,
    COUNT(section.id) AS section_count
FROM chapter, section
WHERE section.chapter = chapter.id
GROUP BY chapter.id, chapter.sequence
HAVING avg_similarity > 0.6
ORDER BY avg_similarity DESC;


-- 16. Similarity distribution
-- Understand how much content relates to a topic
SELECT
    CASE
        WHEN vector::similarity::cosine(embedding, $query_vector) > 0.9 THEN 'Very High'
        WHEN vector::similarity::cosine(embedding, $query_vector) > 0.8 THEN 'High'
        WHEN vector::similarity::cosine(embedding, $query_vector) > 0.7 THEN 'Medium'
        WHEN vector::similarity::cosine(embedding, $query_vector) > 0.6 THEN 'Low'
        ELSE 'Very Low'
    END AS similarity_range,
    COUNT(*) AS count
FROM section
GROUP BY similarity_range
ORDER BY similarity_range DESC;


-- ----------------------------------------------------------------------------
-- HYBRID SEMANTIC + GRAPH PATTERNS
-- ----------------------------------------------------------------------------

-- 17. Semantic search for sections with character
-- Find similar content where Anna appears
SELECT
    s.*,
    vector::similarity::cosine(s.embedding, $query_vector) AS similarity
FROM section s
WHERE s->appears_in->character:anna
  AND vector::similarity::cosine(s.embedding, $query_vector) > 0.7
ORDER BY similarity DESC
LIMIT 5;


-- 18. Semantic search with citation requirement
-- Find similar sections that cite high-reliability sources
SELECT
    s.*,
    vector::similarity::cosine(s.embedding, $query_vector) AS similarity,
    COUNT(s->cites->source WHERE reliability = 'high') AS high_quality_cites
FROM section s
WHERE vector::similarity::cosine(s.embedding, $query_vector) > 0.7
GROUP BY s.id
HAVING high_quality_cites > 0
ORDER BY similarity DESC, high_quality_cites DESC;


-- 19. Semantic search for related concept network
-- Find concepts similar to query and their related concepts
SELECT
    c.*,
    vector::similarity::cosine(c.embedding, $query_vector) AS similarity,
    ->related_to->concept.name AS related_concepts
FROM concept c
WHERE vector::similarity::cosine(c.embedding, $query_vector) > 0.7
ORDER BY similarity DESC;


-- ----------------------------------------------------------------------------
-- CONTEXTUAL RETRIEVAL PATTERNS
-- ----------------------------------------------------------------------------

-- 20. Pre-write semantic context bundle
-- Get comprehensive semantic context for writing
LET $similar_sections = (
    SELECT * FROM section
    WHERE vector::similarity::cosine(embedding, $query_vector) > 0.7
    ORDER BY vector::similarity::cosine(embedding, $query_vector) DESC
    LIMIT 5
);

LET $similar_sources = (
    SELECT * FROM source
    WHERE vector::similarity::cosine(embedding, $query_vector) > 0.7
      AND reliability IN ['high', 'medium']
    ORDER BY vector::similarity::cosine(embedding, $query_vector) DESC
    LIMIT 3
);

LET $similar_concepts = (
    SELECT * FROM concept
    WHERE vector::similarity::cosine(embedding, $query_vector) > 0.7
    ORDER BY vector::similarity::cosine(embedding, $query_vector) DESC
    LIMIT 3
);

RETURN {
    similar_sections: $similar_sections,
    similar_sources: $similar_sources,
    similar_concepts: $similar_concepts
};


-- ----------------------------------------------------------------------------
-- SIMILARITY UTILITIES
-- ----------------------------------------------------------------------------

-- 21. Find duplicate or near-duplicate content
-- Detect sections that are too similar (potential duplicates)
SELECT
    s1.id AS section1,
    s2.id AS section2,
    vector::similarity::cosine(s1.embedding, s2.embedding) AS similarity
FROM section s1, section s2
WHERE s1.id < s2.id  -- Avoid symmetric duplicates
  AND vector::similarity::cosine(s1.embedding, s2.embedding) > 0.95
ORDER BY similarity DESC;


-- 22. Content gap identification
-- Find areas where similar content is sparse
-- (Inverse: low similarity everywhere suggests gap)
SELECT
    $topic_name AS topic,
    COUNT(*) AS total_sections,
    COUNT(CASE WHEN vector::similarity::cosine(embedding, $query_vector) > 0.7 THEN 1 END) AS relevant_sections,
    COUNT(CASE WHEN vector::similarity::cosine(embedding, $query_vector) > 0.7 THEN 1 END) / COUNT(*) AS coverage_ratio
FROM section;


-- ----------------------------------------------------------------------------
-- USAGE NOTES
-- ----------------------------------------------------------------------------

-- Similarity Thresholds (guidelines):
-- - 0.95+: Nearly identical, possible duplicates
-- - 0.85-0.95: Very similar, closely related
-- - 0.75-0.85: Similar, relevant context
-- - 0.65-0.75: Somewhat related, useful for exploration
-- - <0.65: Weakly related or unrelated

-- Best Practices:
-- 1. Adjust thresholds based on your embedding model
-- 2. Use LIMIT to avoid retrieving too many results
-- 3. Combine semantic search with filters (chapter, timeline, status)
-- 4. Store query embeddings to avoid re-computing
-- 5. Use MTREE indexes (defined in schema) for performance

-- Distance Metrics:
-- - COSINE: Most common, works well for normalized embeddings
-- - EUCLIDEAN: Alternative, sensitive to magnitude
-- - MANHATTAN: Less common, faster for high dimensions

-- Performance Tips:
-- - Filter before vector operations when possible
-- - Use LIMIT to reduce processing
-- - Ensure MTREE indexes are defined on embedding fields
-- - Consider caching frequently-used query embeddings
