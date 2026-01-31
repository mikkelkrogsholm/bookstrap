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
