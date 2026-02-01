# Continuity Checking

Continuity verification ensures that all details remain consistent throughout the manuscript, preventing contradictions that break reader immersion.

## Continuity Categories

### 1. Character Continuity

Track all character details across the manuscript to prevent contradictions.

#### Physical Details
- Name spelling variations
- Physical descriptions (height, hair color, eye color, build)
- Distinguishing features (scars, tattoos, mannerisms)
- Age and aging over time
- Clothing and possessions

#### Character State
- Alive/dead status
- Physical condition (injuries, illnesses)
- Emotional state
- Knowledge (what they know and when they learned it)
- Relationships (who they know, how they feel)

#### Behavior Consistency
- Personality traits
- Speech patterns
- Motivations and goals
- Capabilities and skills
- Habits and quirks

### 2. World Details Continuity

Track all world-building elements for consistency.

#### Locations
- Name consistency
- Physical descriptions
- Layout and geography
- Atmosphere and mood
- Accessibility and travel time
- Weather and seasons

#### Objects
- Descriptions
- Ownership
- Location
- Functionality
- State (broken, new, etc.)

#### Rules and Systems
- Magic systems (if fantasy)
- Technology capabilities (if sci-fi)
- Social structures and hierarchies
- Laws and customs
- Economics and trade

### 3. Timeline Continuity

Ensure temporal consistency throughout.

#### Event Sequencing
- Events happen in logical order
- No backward references to future events
- Flashbacks clearly marked
- Time jumps explained

#### Duration Consistency
- Travel times realistic
- Event durations consistent
- Character ages match timeline
- Seasonal progression logical

#### Date Consistency
- Specific dates don't contradict
- Day of week matches calendar
- Historical events accurate
- Character birthdays/ages match

### 4. Plot Thread Continuity

Track all plot threads to ensure resolution.

#### Active Threads
- Introduced when planned
- Advanced regularly
- Not forgotten or dropped
- Resolved before conclusion

#### Cause and Effect
- Actions have consequences
- Consequences mentioned/shown
- No deus ex machina
- Foreshadowing pays off

## Continuity Verification Queries

### Character Detail Consistency

```surql
-- Find character description variations
SELECT
    name,
    description,
    created_at,
    updated_at
FROM character
WHERE name = $character_name
ORDER BY created_at ASC;

-- Check for character state violations
SELECT
    s.id AS section_id,
    s.sequence,
    c.name AS character_name,
    c.status
FROM section s->appears_in->character c
WHERE c.status = 'dead'
AND s.sequence > (
    SELECT MIN(sequence) FROM event
    WHERE description ~ 'death.*' + c.name
);

-- Find character knowledge inconsistencies
SELECT
    c.name,
    s1.sequence AS learns_in,
    s2.sequence AS uses_before
FROM character c
WHERE EXISTS (
    SELECT * FROM section s2
    WHERE s2->appears_in->c
    AND s2.sequence < (
        SELECT MIN(s1.sequence)
        FROM section s1
        WHERE s1.content ~ 'learns about'
    )
);
```

### Location Consistency

```surql
-- Find location description variations
SELECT
    name,
    description,
    created_at,
    updated_at
FROM location
WHERE name = $location_name
ORDER BY created_at ASC;

-- Check location introduction violations
SELECT
    s.id AS section_id,
    s.sequence,
    l.name AS location_name,
    l.introduced
FROM section s->located_in->location l
WHERE l.introduced = false;

-- Find first mention of each location
SELECT
    l.name,
    MIN(s.sequence) AS first_mentioned
FROM section s->located_in->location l
GROUP BY l.name
ORDER BY first_mentioned ASC;
```

### Timeline Violations

```surql
-- Find events with contradictory dates and sequences
SELECT
    e1.name AS event1,
    e1.sequence AS seq1,
    e1.date AS date1,
    e2.name AS event2,
    e2.sequence AS seq2,
    e2.date AS date2
FROM event e1, event e2
WHERE e1.sequence < e2.sequence
AND e1.date > e2.date;

-- Check for character age consistency
SELECT
    c.name,
    e1.name AS birth_event,
    e1.date AS birth_date,
    e2.name AS current_event,
    e2.date AS current_date,
    time::diff(e1.date, e2.date) AS age_at_event
FROM character c
WHERE age_at_event < 0;  -- Born after event they participated in
```

### Plot Thread Tracking

```surql
-- Find unresolved plot threads
SELECT
    id,
    thread_name,
    description,
    introduced_in_chapter,
    last_mentioned_chapter,
    status
FROM plot_thread
WHERE status != 'resolved'
AND last_mentioned_chapter < (
    SELECT MAX(sequence) FROM chapter
) - 3;  -- Not mentioned in last 3 chapters

-- Check foreshadowing payoff
SELECT
    f.id,
    f.foreshadowing_text,
    f.introduced_in_section,
    f.expected_payoff_chapter,
    f.actual_payoff_section
FROM foreshadowing f
WHERE f.actual_payoff_section IS NULL
AND (SELECT MAX(sequence) FROM chapter) >= f.expected_payoff_chapter;
```

## Contradiction Detection

### Automated Detection Patterns

**Physical Description Contradictions**:
- "blue eyes" vs "brown eyes"
- "tall" vs "short"
- "blonde hair" vs "dark hair"

**State Contradictions**:
- Character appears after death
- Object used after destruction
- Location visited after closure

**Knowledge Contradictions**:
- Character knows information before learning it
- Character forgets established knowledge
- Information revealed before discovery

### Detection Query Pattern

```surql
-- Generic contradiction detector
SELECT
    s1.id AS section1,
    s1.content AS content1,
    s2.id AS section2,
    s2.content AS content2,
    'Potential contradiction' AS flag
FROM section s1, section s2
WHERE s1.sequence < s2.sequence
AND s1.content ~ $pattern1
AND s2.content ~ $pattern2
AND $pattern1 CONFLICTS WITH $pattern2;
```

## Continuity Error Types

### Critical Errors
**Impact**: Break story logic
**Action**: Must fix immediately

- Dead character appears alive
- Timeline impossible (travel time, aging)
- Laws of world violated
- Plot hole created

### High Priority Errors
**Impact**: Noticeable inconsistency
**Action**: Should fix before publication

- Character description changes
- Location details contradict
- Character knowledge inconsistent
- Minor timeline issues

### Medium Priority Errors
**Impact**: Might confuse careful readers
**Action**: Fix if easy, otherwise document

- Minor detail variations
- Implied timeline inconsistencies
- Small personality shifts
- Background detail changes

### Low Priority Errors
**Impact**: Unlikely to be noticed
**Action**: Track but may not need fixing

- Trivial detail variations
- Stylistic differences
- Minor word choice shifts

## Continuity Tracking System

### Character Detail Log

```surql
-- Log all character details as they're established
CREATE character_detail SET
    character = character:anna,
    detail_type = "physical",
    detail = "blue eyes",
    established_in = section:ch2_s1,
    established_at = time::now();

-- Query character details
SELECT
    detail_type,
    detail,
    established_in,
    established_at
FROM character_detail
WHERE character = character:anna
ORDER BY established_at ASC;
```

### World Rule Log

```surql
-- Log world-building rules
CREATE world_rule SET
    rule_name = "magic_system",
    rule = "Magic requires spoken incantations",
    established_in = section:ch1_s3,
    exceptions = ["Silent spells possible for masters"],
    established_at = time::now();

-- Verify rule compliance
SELECT * FROM section
WHERE content ~ 'cast spell'
AND NOT (content ~ 'incantation' OR content ~ 'master');
```

## Continuity Check Workflow

### Pre-Writing Check
Before writing a new section:
1. Query all relevant character states
2. Verify timeline position
3. Check active plot threads
4. Review location details
5. Confirm world rules

### Post-Writing Check
After writing a section:
1. Extract new details introduced
2. Compare against existing details
3. Flag potential contradictions
4. Update character/location/event records
5. Log new world rules

### Full Manuscript Check
Before marking book complete:
1. Run all contradiction queries
2. Verify all plot threads resolved
3. Check timeline end-to-end
4. Validate character arcs complete
5. Confirm world consistency

## Continuity Error Resolution

### Resolution Strategies

**Strategy 1: Retcon Earlier Content**
- Update earlier section to match later
- Use if earlier detail less important
- Document change in git commit

**Strategy 2: Fix Later Content**
- Update later section to match earlier
- Use if earlier detail more critical
- Preserve established canon

**Strategy 3: Add Bridging Content**
- Insert explanation for change
- "Anna dyed her hair from blonde to brown"
- Makes contradiction intentional

**Strategy 4: Remove Detail**
- Delete contradicting detail if not essential
- Safest option when detail adds little
- Avoids need to track going forward

### Resolution Query Pattern

```surql
-- Update character detail to resolve contradiction
UPDATE character:anna SET
    description = string::replace(description, "blue eyes", "brown eyes");

-- Log the resolution
CREATE continuity_fix SET
    issue_type = "character_description_contradiction",
    sections_affected = [section:ch2_s1, section:ch8_s3],
    resolution = "Updated ch2_s1 to match ch8_s3 (brown eyes)",
    resolved_at = time::now();
```

## Cross-Reference System

Track all mentions of key elements for easy continuity verification.

```surql
-- Create cross-reference
CREATE cross_reference SET
    element_type = "character",
    element_id = character:anna,
    element_name = "Anna",
    section = section:ch3_s2,
    mention_type = "appearance",
    context = "Anna enters the safehouse",
    created_at = time::now();

-- Query all mentions
SELECT
    section.id,
    section.sequence,
    mention_type,
    context
FROM cross_reference
WHERE element_id = character:anna
ORDER BY section.sequence ASC;
```

## Best Practices

1. **Establish early**: Define details clearly in early chapters
2. **Document extensively**: Log all important details in database
3. **Check frequently**: Run continuity queries after each section
4. **Fix immediately**: Don't accumulate continuity debt
5. **Prefer consistency**: When in doubt, match earlier content
6. **Track changes**: Log all continuity fixes for transparency
7. **Use database**: Don't rely on memory for details
8. **Query before writing**: Prevent contradictions rather than fixing them

## Supporting Queries

See `consistency-check.surql` for comprehensive database queries for automated continuity verification.
