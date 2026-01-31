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
