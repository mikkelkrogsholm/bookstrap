-- ============================================================================
-- Bookstrap Core Content Schema
-- ============================================================================
-- This schema defines the core content tables for the Bookstrap autonomous
-- book writing framework. All tables are SCHEMAFULL to enforce strict schema
-- validation.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- TABLE: chapter
-- ----------------------------------------------------------------------------
-- Stores book chapters with content, embeddings, and metadata
DEFINE TABLE chapter SCHEMAFULL;

-- Primary content field
DEFINE FIELD content ON TABLE chapter TYPE string
    COMMENT "The chapter's full markdown content";

-- Vector embedding for semantic search
DEFINE FIELD embedding ON TABLE chapter TYPE array<float>
    COMMENT "Vector embedding for semantic search (dimensions must match config)";

-- Sequence and ordering
DEFINE FIELD sequence ON TABLE chapter TYPE int
    COMMENT "Chapter order in the book (1-based)";

-- Word count for tracking progress
DEFINE FIELD word_count ON TABLE chapter TYPE int
    COMMENT "Total word count for the chapter";

-- Chapter status tracking
DEFINE FIELD status ON TABLE chapter TYPE string
    ASSERT $value IN ["draft", "in_progress", "complete", "edited"]
    COMMENT "Current status of the chapter";

-- Timestamp fields
DEFINE FIELD created_at ON TABLE chapter TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when chapter was created";

DEFINE FIELD updated_at ON TABLE chapter TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when chapter was last modified";


-- ----------------------------------------------------------------------------
-- TABLE: section
-- ----------------------------------------------------------------------------
-- Stores chapter sections with content, embeddings, and chapter references
DEFINE TABLE section SCHEMAFULL;

-- Primary content field
DEFINE FIELD content ON TABLE section TYPE string
    COMMENT "The section's full markdown content";

-- Vector embedding for semantic search
DEFINE FIELD embedding ON TABLE section TYPE array<float>
    COMMENT "Vector embedding for semantic search (dimensions must match config)";

-- Reference to parent chapter
DEFINE FIELD chapter ON TABLE section TYPE record<chapter>
    COMMENT "Reference to the parent chapter";

-- Sequence within chapter
DEFINE FIELD sequence ON TABLE section TYPE int
    COMMENT "Section order within the chapter (1-based)";

-- Timestamp fields
DEFINE FIELD created_at ON TABLE section TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when section was created";

DEFINE FIELD updated_at ON TABLE section TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when section was last modified";


-- ----------------------------------------------------------------------------
-- TABLE: brd
-- ----------------------------------------------------------------------------
-- Stores Book Requirement Documents with versioning
DEFINE TABLE brd SCHEMAFULL;

-- Primary content field
DEFINE FIELD content ON TABLE brd TYPE string
    COMMENT "The BRD's full markdown content";

-- Version tracking
DEFINE FIELD version ON TABLE brd TYPE string
    COMMENT "Semantic version (e.g., 1.0.0, 1.1.0)";

-- Timestamp fields
DEFINE FIELD created_at ON TABLE brd TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when BRD version was created";

DEFINE FIELD updated_at ON TABLE brd TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when BRD was last modified";


-- ----------------------------------------------------------------------------
-- TABLE: source
-- ----------------------------------------------------------------------------
-- Stores research sources with content, embeddings, and metadata for tracking
-- information sources during the book writing process
DEFINE TABLE source SCHEMAFULL;

-- Title of the source
DEFINE FIELD title ON TABLE source TYPE string
    COMMENT "Title or name of the source document";

-- Primary content field
DEFINE FIELD content ON TABLE source TYPE string
    COMMENT "The source's full content (text, markdown, or extracted content)";

-- Vector embedding for semantic search
DEFINE FIELD embedding ON TABLE source TYPE array<float>
    COMMENT "Vector embedding for semantic search (dimensions must match config)";

-- Optional URL for web sources
DEFINE FIELD url ON TABLE source TYPE option<string>
    COMMENT "Optional URL if source is from the web";

-- Source type classification
DEFINE FIELD source_type ON TABLE source TYPE string
    ASSERT $value IN ["primary", "secondary", "web"]
    COMMENT "Type of source: primary (original research), secondary (books/articles), or web";

-- Source reliability assessment
DEFINE FIELD reliability ON TABLE source TYPE string
    ASSERT $value IN ["high", "medium", "low"]
    COMMENT "Reliability rating of the source";

-- Ingestion timestamp
DEFINE FIELD ingested_at ON TABLE source TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when source was ingested into the system";

-- Ingestion phase tracking
DEFINE FIELD ingested_during ON TABLE source TYPE string
    ASSERT $value IN ["bootstrap", "research", "writing"]
    COMMENT "Phase during which the source was ingested";


-- ----------------------------------------------------------------------------
-- TABLE: knowledge_gap
-- ----------------------------------------------------------------------------
-- Tracks identified knowledge gaps during research and writing, enabling
-- autonomous gap resolution
DEFINE TABLE knowledge_gap SCHEMAFULL;

-- The question or gap identified
DEFINE FIELD question ON TABLE knowledge_gap TYPE string
    COMMENT "The knowledge gap expressed as a question or topic";

-- Context around the gap
DEFINE FIELD context ON TABLE knowledge_gap TYPE string
    COMMENT "Context or reasoning for why this gap was identified";

-- Resolution status
DEFINE FIELD resolved ON TABLE knowledge_gap TYPE bool
    DEFAULT false
    COMMENT "Whether the knowledge gap has been resolved";

-- Reference to resolving source
DEFINE FIELD resolved_by ON TABLE knowledge_gap TYPE option<record<source>>
    COMMENT "Optional reference to the source that resolved this gap";

-- Creation timestamp
DEFINE FIELD created_at ON TABLE knowledge_gap TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when knowledge gap was identified";


-- ----------------------------------------------------------------------------
-- TABLE: character
-- ----------------------------------------------------------------------------
-- Stores character entities with descriptions, embeddings, and tracking
DEFINE TABLE character SCHEMAFULL;

-- Character name
DEFINE FIELD name ON TABLE character TYPE string
    COMMENT "The character's name";

-- Character description
DEFINE FIELD description ON TABLE character TYPE string
    COMMENT "Description of the character";

-- Vector embedding for semantic search
DEFINE FIELD embedding ON TABLE character TYPE array<float>
    COMMENT "Vector embedding for semantic search (dimensions must match config)";

-- Reference to section where character was introduced
DEFINE FIELD introduced_in ON TABLE character TYPE option<record<section>>
    COMMENT "Reference to the section where this character was first introduced";

-- Character status
DEFINE FIELD status ON TABLE character TYPE string
    DEFAULT "alive"
    COMMENT "Current status of the character (e.g., alive, deceased, unknown)";

-- Timestamp fields
DEFINE FIELD created_at ON TABLE character TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when character was created";

DEFINE FIELD updated_at ON TABLE character TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when character was last modified";


-- ----------------------------------------------------------------------------
-- TABLE: location
-- ----------------------------------------------------------------------------
-- Stores location entities with descriptions, embeddings, and introduction tracking
DEFINE TABLE location SCHEMAFULL;

-- Location name
DEFINE FIELD name ON TABLE location TYPE string
    COMMENT "The location's name";

-- Location description
DEFINE FIELD description ON TABLE location TYPE string
    COMMENT "Description of the location";

-- Vector embedding for semantic search
DEFINE FIELD embedding ON TABLE location TYPE array<float>
    COMMENT "Vector embedding for semantic search (dimensions must match config)";

-- Whether location has been introduced in the narrative
DEFINE FIELD introduced ON TABLE location TYPE bool
    DEFAULT false
    COMMENT "Whether this location has been introduced in the narrative";

-- Timestamp fields
DEFINE FIELD created_at ON TABLE location TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when location was created";

DEFINE FIELD updated_at ON TABLE location TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when location was last modified";


-- ----------------------------------------------------------------------------
-- TABLE: event
-- ----------------------------------------------------------------------------
-- Stores event entities with descriptions, embeddings, and temporal sequencing
DEFINE TABLE event SCHEMAFULL;

-- Event name
DEFINE FIELD name ON TABLE event TYPE string
    COMMENT "The event's name or title";

-- Event description
DEFINE FIELD description ON TABLE event TYPE string
    COMMENT "Description of the event";

-- Vector embedding for semantic search
DEFINE FIELD embedding ON TABLE event TYPE array<float>
    COMMENT "Vector embedding for semantic search (dimensions must match config)";

-- Event sequence in the narrative
DEFINE FIELD sequence ON TABLE event TYPE int
    COMMENT "Sequential order of the event in the narrative timeline";

-- Optional date/time for the event
DEFINE FIELD date ON TABLE event TYPE option<datetime>
    COMMENT "Optional date/time when the event occurs in the narrative";

-- Timestamp fields
DEFINE FIELD created_at ON TABLE event TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when event was created";

DEFINE FIELD updated_at ON TABLE event TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when event was last modified";


-- ----------------------------------------------------------------------------
-- TABLE: concept
-- ----------------------------------------------------------------------------
-- Stores concept entities with descriptions and embeddings for thematic tracking
DEFINE TABLE concept SCHEMAFULL;

-- Concept name
DEFINE FIELD name ON TABLE concept TYPE string
    COMMENT "The concept's name or title";

-- Concept description
DEFINE FIELD description ON TABLE concept TYPE string
    COMMENT "Description of the concept";

-- Vector embedding for semantic search
DEFINE FIELD embedding ON TABLE concept TYPE array<float>
    COMMENT "Vector embedding for semantic search (dimensions must match config)";

-- Timestamp fields
DEFINE FIELD created_at ON TABLE concept TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when concept was created";

DEFINE FIELD updated_at ON TABLE concept TYPE datetime
    VALUE time::now()
    COMMENT "Timestamp when concept was last modified";


-- ============================================================================
-- Vector Search Indexes
-- ============================================================================
-- These indexes enable semantic search using cosine similarity on embedding
-- fields. MTREE algorithm provides efficient k-nearest neighbors (kNN) and
-- Approximate Nearest Neighbor (ANN) operations for high-dimensional vectors.
-- ============================================================================

-- Vector index for chapter embeddings
DEFINE INDEX idx_chapter_embedding
    ON chapter
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on chapter embeddings";

-- Vector index for section embeddings
DEFINE INDEX idx_section_embedding
    ON section
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on section embeddings";

-- Vector index for source embeddings
DEFINE INDEX idx_source_embedding
    ON source
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on source embeddings";

-- Vector index for character embeddings
DEFINE INDEX idx_character_embedding
    ON character
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on character embeddings";

-- Vector index for location embeddings
DEFINE INDEX idx_location_embedding
    ON location
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on location embeddings";

-- Vector index for event embeddings
DEFINE INDEX idx_event_embedding
    ON event
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on event embeddings";

-- Vector index for concept embeddings
DEFINE INDEX idx_concept_embedding
    ON concept
    FIELDS embedding
    MTREE DIMENSION 1536 DIST COSINE TYPE F32
    COMMENT "Vector index for semantic search on concept embeddings";


-- ============================================================================
-- Edge Tables (Graph Relationships)
-- ============================================================================
-- These edge tables define relationships between entities in the graph database.
-- All edge tables are SCHEMAFULL to enforce strict schema validation.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- EDGE TABLE: appears_in
-- ----------------------------------------------------------------------------
-- Links characters to the sections where they appear
DEFINE TABLE appears_in SCHEMAFULL;

DEFINE FIELD in ON TABLE appears_in TYPE record<character>
    COMMENT "The character that appears";

DEFINE FIELD out ON TABLE appears_in TYPE record<section>
    COMMENT "The section where the character appears";

DEFINE FIELD created_at ON TABLE appears_in TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- ----------------------------------------------------------------------------
-- EDGE TABLE: located_in
-- ----------------------------------------------------------------------------
-- Links sections to the locations where they take place
DEFINE TABLE located_in SCHEMAFULL;

DEFINE FIELD in ON TABLE located_in TYPE record<section>
    COMMENT "The section";

DEFINE FIELD out ON TABLE located_in TYPE record<location>
    COMMENT "The location where the section takes place";

DEFINE FIELD created_at ON TABLE located_in TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- ----------------------------------------------------------------------------
-- EDGE TABLE: cites
-- ----------------------------------------------------------------------------
-- Links sections to the sources they cite
DEFINE TABLE cites SCHEMAFULL;

DEFINE FIELD in ON TABLE cites TYPE record<section>
    COMMENT "The section that cites";

DEFINE FIELD out ON TABLE cites TYPE record<source>
    COMMENT "The source being cited";

DEFINE FIELD created_at ON TABLE cites TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- ----------------------------------------------------------------------------
-- EDGE TABLE: supports
-- ----------------------------------------------------------------------------
-- Links sources to the concepts they support
DEFINE TABLE supports SCHEMAFULL;

DEFINE FIELD in ON TABLE supports TYPE record<source>
    COMMENT "The source that supports";

DEFINE FIELD out ON TABLE supports TYPE record<concept>
    COMMENT "The concept being supported";

DEFINE FIELD created_at ON TABLE supports TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- ----------------------------------------------------------------------------
-- EDGE TABLE: precedes
-- ----------------------------------------------------------------------------
-- Links events in temporal sequence (event comes before another event)
DEFINE TABLE precedes SCHEMAFULL;

DEFINE FIELD in ON TABLE precedes TYPE record<event>
    COMMENT "The earlier event";

DEFINE FIELD out ON TABLE precedes TYPE record<event>
    COMMENT "The later event";

DEFINE FIELD created_at ON TABLE precedes TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- ----------------------------------------------------------------------------
-- EDGE TABLE: follows
-- ----------------------------------------------------------------------------
-- Links events in temporal sequence (event comes after another event)
DEFINE TABLE follows SCHEMAFULL;

DEFINE FIELD in ON TABLE follows TYPE record<event>
    COMMENT "The later event";

DEFINE FIELD out ON TABLE follows TYPE record<event>
    COMMENT "The earlier event";

DEFINE FIELD created_at ON TABLE follows TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- ----------------------------------------------------------------------------
-- EDGE TABLE: knows
-- ----------------------------------------------------------------------------
-- Links characters who know each other
DEFINE TABLE knows SCHEMAFULL;

DEFINE FIELD in ON TABLE knows TYPE record<character>
    COMMENT "The character who knows";

DEFINE FIELD out ON TABLE knows TYPE record<character>
    COMMENT "The character being known";

DEFINE FIELD created_at ON TABLE knows TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";


-- ----------------------------------------------------------------------------
-- EDGE TABLE: related_to
-- ----------------------------------------------------------------------------
-- Links concepts that are related to each other
DEFINE TABLE related_to SCHEMAFULL;

DEFINE FIELD in ON TABLE related_to TYPE record<concept>
    COMMENT "The source concept";

DEFINE FIELD out ON TABLE related_to TYPE record<concept>
    COMMENT "The related concept";

DEFINE FIELD created_at ON TABLE related_to TYPE datetime
    DEFAULT time::now()
    COMMENT "Timestamp when relationship was created";
