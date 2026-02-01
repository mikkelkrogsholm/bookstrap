-- ============================================================================
-- Bookstrap Complete Database Schema
-- ============================================================================
-- This is the complete, reference schema for the Bookstrap database.
-- It includes all tables, fields, indexes, and relationships needed for
-- autonomous book writing with hybrid RAG (semantic + graph + timeline).
--
-- This file is a reference copy for the surrealdb skill. The authoritative
-- schema is in /schema/bookstrap.surql at the project root.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- CORE CONTENT TABLES
-- ----------------------------------------------------------------------------

-- Chapter table: Top-level manuscript organization
DEFINE TABLE chapter SCHEMAFULL;
DEFINE FIELD content ON TABLE chapter TYPE string
    COMMENT "The chapter's full markdown content";
DEFINE FIELD embedding ON TABLE chapter TYPE array<float>
    COMMENT "Vector embedding for semantic search";
DEFINE FIELD sequence ON TABLE chapter TYPE int
    COMMENT "Chapter order in the book (1-based)";
DEFINE FIELD word_count ON TABLE chapter TYPE int
    COMMENT "Total word count for the chapter";
DEFINE FIELD status ON TABLE chapter TYPE string
    ASSERT $value IN ["draft", "in_progress", "complete", "edited"]
    COMMENT "Current status of the chapter";
DEFINE FIELD created_at ON TABLE chapter TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when chapter was created";
DEFINE FIELD updated_at ON TABLE chapter TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when chapter was last modified";


-- Section table: Chapter subdivisions
DEFINE TABLE section SCHEMAFULL;
DEFINE FIELD content ON TABLE section TYPE string
    COMMENT "The section's full markdown content";
DEFINE FIELD embedding ON TABLE section TYPE array<float>
    COMMENT "Vector embedding for semantic search";
DEFINE FIELD chapter ON TABLE section TYPE record<chapter>
    COMMENT "Reference to the parent chapter";
DEFINE FIELD sequence ON TABLE section TYPE int
    COMMENT "Section order within the chapter (1-based)";
DEFINE FIELD created_at ON TABLE section TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when section was created";
DEFINE FIELD updated_at ON TABLE section TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when section was last modified";


-- BRD table: Book Requirements Documents with versioning
DEFINE TABLE brd SCHEMAFULL;
DEFINE FIELD content ON TABLE brd TYPE string
    COMMENT "The BRD's full markdown content";
DEFINE FIELD version ON TABLE brd TYPE string
    COMMENT "Semantic version (e.g., 1.0.0, 1.1.0)";
DEFINE FIELD created_at ON TABLE brd TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when BRD version was created";
DEFINE FIELD updated_at ON TABLE brd TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when BRD was last modified";


-- ----------------------------------------------------------------------------
-- RESEARCH AND SOURCE TABLES
-- ----------------------------------------------------------------------------

-- Source table: Research materials and citations
DEFINE TABLE source SCHEMAFULL;
DEFINE FIELD title ON TABLE source TYPE string
    COMMENT "Title or name of the source document";
DEFINE FIELD content ON TABLE source TYPE string
    COMMENT "The source's full content";
DEFINE FIELD embedding ON TABLE source TYPE array<float>
    COMMENT "Vector embedding for semantic search";
DEFINE FIELD url ON TABLE source TYPE option<string>
    COMMENT "Optional URL if source is from the web";
DEFINE FIELD source_type ON TABLE source TYPE string
    ASSERT $value IN ["primary", "secondary", "web"]
    COMMENT "Type of source";
DEFINE FIELD reliability ON TABLE source TYPE string
    ASSERT $value IN ["high", "medium", "low"]
    COMMENT "Reliability rating of the source";
DEFINE FIELD ingested_at ON TABLE source TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when source was ingested";
DEFINE FIELD ingested_during ON TABLE source TYPE string
    ASSERT $value IN ["bootstrap", "research", "writing"]
    COMMENT "Phase during which the source was ingested";


-- Knowledge gap table: Tracks research needs
DEFINE TABLE knowledge_gap SCHEMAFULL;
DEFINE FIELD question ON TABLE knowledge_gap TYPE string
    COMMENT "The knowledge gap expressed as a question or topic";
DEFINE FIELD context ON TABLE knowledge_gap TYPE string
    COMMENT "Context or reasoning for why this gap was identified";
DEFINE FIELD resolved ON TABLE knowledge_gap TYPE bool
    DEFAULT false
    COMMENT "Whether the knowledge gap has been resolved";
DEFINE FIELD resolved_by ON TABLE knowledge_gap TYPE option<record<source>>
    COMMENT "Optional reference to the source that resolved this gap";
DEFINE FIELD created_at ON TABLE knowledge_gap TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when knowledge gap was identified";


-- ----------------------------------------------------------------------------
-- ENTITY TABLES
-- ----------------------------------------------------------------------------

-- Character table: Fiction character tracking
DEFINE TABLE character SCHEMAFULL;
DEFINE FIELD name ON TABLE character TYPE string
    COMMENT "The character's name";
DEFINE FIELD description ON TABLE character TYPE string
    COMMENT "Description of the character";
DEFINE FIELD embedding ON TABLE character TYPE array<float>
    COMMENT "Vector embedding for semantic search";
DEFINE FIELD introduced_in ON TABLE character TYPE option<record<section>>
    COMMENT "Reference to the section where this character was first introduced";
DEFINE FIELD status ON TABLE character TYPE string
    DEFAULT "alive"
    COMMENT "Current status of the character";
DEFINE FIELD created_at ON TABLE character TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when character was created";
DEFINE FIELD updated_at ON TABLE character TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when character was last modified";


-- Location table: Place tracking
DEFINE TABLE location SCHEMAFULL;
DEFINE FIELD name ON TABLE location TYPE string
    COMMENT "The location's name";
DEFINE FIELD description ON TABLE location TYPE string
    COMMENT "Description of the location";
DEFINE FIELD embedding ON TABLE location TYPE array<float>
    COMMENT "Vector embedding for semantic search";
DEFINE FIELD introduced ON TABLE location TYPE bool
    DEFAULT false
    COMMENT "Whether this location has been introduced in the narrative";
DEFINE FIELD created_at ON TABLE location TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when location was created";
DEFINE FIELD updated_at ON TABLE location TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when location was last modified";


-- Event table: Timeline event tracking
DEFINE TABLE event SCHEMAFULL;
DEFINE FIELD name ON TABLE event TYPE string
    COMMENT "The event's name or title";
DEFINE FIELD description ON TABLE event TYPE string
    COMMENT "Description of the event";
DEFINE FIELD embedding ON TABLE event TYPE array<float>
    COMMENT "Vector embedding for semantic search";
DEFINE FIELD sequence ON TABLE event TYPE int
    COMMENT "Sequential order of the event in the narrative timeline";
DEFINE FIELD date ON TABLE event TYPE option<datetime>
    COMMENT "Optional date/time when the event occurs";
DEFINE FIELD created_at ON TABLE event TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when event was created";
DEFINE FIELD updated_at ON TABLE event TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when event was last modified";


-- Concept table: Thematic and conceptual tracking
DEFINE TABLE concept SCHEMAFULL;
DEFINE FIELD name ON TABLE concept TYPE string
    COMMENT "The concept's name or title";
DEFINE FIELD description ON TABLE concept TYPE string
    COMMENT "Description of the concept";
DEFINE FIELD embedding ON TABLE concept TYPE array<float>
    COMMENT "Vector embedding for semantic search";
DEFINE FIELD created_at ON TABLE concept TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when concept was created";
DEFINE FIELD updated_at ON TABLE concept TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when concept was last modified";


-- ----------------------------------------------------------------------------
-- VECTOR SEARCH INDEXES
-- ----------------------------------------------------------------------------
-- MTREE indexes enable efficient k-nearest neighbor (kNN) and Approximate
-- Nearest Neighbor (ANN) operations for semantic search.
--
-- IMPORTANT: Dimension must match your embedding provider:
-- - Gemini text-embedding-004: 768
-- - OpenAI text-embedding-3-small: 1536
-- - Ollama nomic-embed-text: 768
-- ----------------------------------------------------------------------------

DEFINE INDEX idx_chapter_embedding
    ON chapter
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on chapter embeddings";

DEFINE INDEX idx_section_embedding
    ON section
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on section embeddings";

DEFINE INDEX idx_source_embedding
    ON source
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on source embeddings";

DEFINE INDEX idx_character_embedding
    ON character
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on character embeddings";

DEFINE INDEX idx_location_embedding
    ON location
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on location embeddings";

DEFINE INDEX idx_event_embedding
    ON event
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on event embeddings";

DEFINE INDEX idx_concept_embedding
    ON concept
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on concept embeddings";


-- ----------------------------------------------------------------------------
-- EDGE TABLES (GRAPH RELATIONSHIPS)
-- ----------------------------------------------------------------------------
-- These edge tables define the graph structure of the knowledge base.
-- Use RELATE statements to create relationships between entities.
-- ----------------------------------------------------------------------------

-- appears_in: Links characters to sections where they appear
DEFINE TABLE appears_in SCHEMAFULL;
DEFINE FIELD in ON TABLE appears_in TYPE record<character>
    COMMENT "The character that appears";
DEFINE FIELD out ON TABLE appears_in TYPE record<section>
    COMMENT "The section where the character appears";
DEFINE FIELD created_at ON TABLE appears_in TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- located_in: Links sections to locations
DEFINE TABLE located_in SCHEMAFULL;
DEFINE FIELD in ON TABLE located_in TYPE record<section>
    COMMENT "The section";
DEFINE FIELD out ON TABLE located_in TYPE record<location>
    COMMENT "The location where the section takes place";
DEFINE FIELD created_at ON TABLE located_in TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- cites: Links sections to sources they cite
DEFINE TABLE cites SCHEMAFULL;
DEFINE FIELD in ON TABLE cites TYPE record<section>
    COMMENT "The section that cites";
DEFINE FIELD out ON TABLE cites TYPE record<source>
    COMMENT "The source being cited";
DEFINE FIELD created_at ON TABLE cites TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- supports: Links sources to concepts they support
DEFINE TABLE supports SCHEMAFULL;
DEFINE FIELD in ON TABLE supports TYPE record<source>
    COMMENT "The source that supports";
DEFINE FIELD out ON TABLE supports TYPE record<concept>
    COMMENT "The concept being supported";
DEFINE FIELD created_at ON TABLE supports TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- precedes: Links events in chronological order
DEFINE TABLE precedes SCHEMAFULL;
DEFINE FIELD in ON TABLE precedes TYPE record<event>
    COMMENT "The earlier event";
DEFINE FIELD out ON TABLE precedes TYPE record<event>
    COMMENT "The later event";
DEFINE FIELD created_at ON TABLE precedes TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- follows: Inverse of precedes
DEFINE TABLE follows SCHEMAFULL;
DEFINE FIELD in ON TABLE follows TYPE record<event>
    COMMENT "The later event";
DEFINE FIELD out ON TABLE follows TYPE record<event>
    COMMENT "The earlier event";
DEFINE FIELD created_at ON TABLE follows TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- knows: Links characters who know each other
DEFINE TABLE knows SCHEMAFULL;
DEFINE FIELD in ON TABLE knows TYPE record<character>
    COMMENT "The character who knows";
DEFINE FIELD out ON TABLE knows TYPE record<character>
    COMMENT "The character being known";
DEFINE FIELD created_at ON TABLE knows TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- related_to: Links related concepts
DEFINE TABLE related_to SCHEMAFULL;
DEFINE FIELD in ON TABLE related_to TYPE record<concept>
    COMMENT "The source concept";
DEFINE FIELD out ON TABLE related_to TYPE record<concept>
    COMMENT "The related concept";
DEFINE FIELD created_at ON TABLE related_to TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- ----------------------------------------------------------------------------
-- USAGE NOTES
-- ----------------------------------------------------------------------------
-- This schema supports hybrid RAG queries combining:
-- 1. Semantic search via vector embeddings and MTREE indexes
-- 2. Graph traversal via RELATE edges
-- 3. Timeline queries via sequence and date fields
--
-- Example hybrid query:
-- SELECT * FROM section
-- WHERE embedding <|5|> $query_vector
--   AND ->appears_in->character:anna
--   AND sequence < $current_sequence
-- ORDER BY vector::similarity::cosine(embedding, $query_vector) DESC;
--
-- This retrieves sections that are:
-- - Semantically similar to query
-- - Contain character Anna
-- - Occur before current timeline point
-- ----------------------------------------------------------------------------
