# Style and Line-Level Editing

Line-level editing focuses on improving prose quality, clarity, and flow while maintaining the author's voice.

## Line-Level Editing Principles

### 1. Clarity First
Every sentence should convey its meaning without ambiguity.

**Common Clarity Issues**:
- Vague pronouns ("it", "they" without clear antecedent)
- Misplaced modifiers ("Walking down the street, the house appeared")
- Unclear references ("This led to problems" — what is "this"?)
- Jargon without explanation
- Passive voice obscuring actor

**Fix Pattern**:
- Identify ambiguous references
- Rewrite for specificity
- Make actors and actions explicit
- Define technical terms
- Use active voice when clearer

### 2. Concision
Eliminate unnecessary words without losing meaning or voice.

**Wordy Patterns to Reduce**:
- Redundant pairs: "each and every", "first and foremost"
- Filler phrases: "it is important to note that", "in order to"
- Weak intensifiers: "very", "really", "quite", "rather"
- Unnecessary qualifiers: "kind of", "sort of", "basically"
- Inflated verbs: "utilize" → "use", "implement" → "do"

**Concision Guidelines**:
- Prefer shorter words when meaning identical
- Remove phrases that add no information
- Combine sentences when closely related
- Cut adverbs that repeat verb meaning ("shouted loudly")
- Eliminate throat-clearing openings

### 3. Rhythm and Flow
Vary sentence structure and length to create engaging rhythm.

**Sentence Variety**:
- Mix short (< 10 words) and long (> 20 words) sentences
- Vary sentence openings (don't start every sentence with subject)
- Use fragments strategically for emphasis
- Balance simple and complex constructions
- Create rhythm through repetition (anaphora, epistrophe)

**Flow Techniques**:
- Use transitions between ideas
- Maintain parallel structure in lists
- Echo key words for coherence
- Vary paragraph length
- End sentences with emphasis

## Sentence-Level Analysis

### Sentence Length Distribution

**Ideal Distribution** (varies by genre and voice):
- Short (< 10 words): 20-30%
- Medium (10-20 words): 40-50%
- Long (> 20 words): 20-30%

**Analysis Query Pattern**:
```
For each section:
1. Split into sentences
2. Count words per sentence
3. Calculate distribution
4. Flag if outside target range
```

**Example**:
```
Section average: 15 words/sentence ✓
Distribution:
- Short: 25% ✓
- Medium: 50% ✓
- Long: 25% ✓

Section average: 8 words/sentence ✗ (too choppy)
Distribution:
- Short: 70% ✗
- Medium: 25%
- Long: 5%
→ Suggestion: Combine some short sentences
```

### Sentence Opening Variety

**Avoid Monotony**:
- Don't start every sentence with subject
- Vary with prepositional phrases, adverbs, conjunctions
- Use occasional inversions
- Start with dependent clauses

**Example — Monotonous**:
```
Anna entered the room. She saw the documents. She grabbed them. She ran.
```

**Example — Varied**:
```
Anna entered the room. On the desk lay the documents. Grabbing them, she ran.
```

## Word Choice

### Precision
Choose words that convey exact meaning.

**Vague → Precise**:
- "went" → "walked", "ran", "crept", "rushed"
- "said" → "whispered", "shouted", "muttered", "declared"
- "thing" → specific noun
- "good" → "effective", "beneficial", "skilled", "pleasant"
- "bad" → "harmful", "ineffective", "corrupt", "unpleasant"

### Concrete vs. Abstract
Balance concrete details with abstract ideas.

**Too Abstract**:
```
The situation was difficult and caused emotional distress.
```

**More Concrete**:
```
Anna's hands trembled as she read the telegram.
```

### Sensory Details
Engage multiple senses for immersive prose.

**Senses to Include**:
- Visual: colors, shapes, lighting
- Auditory: sounds, volume, tone
- Tactile: textures, temperature, pressure
- Olfactory: smells, aromas
- Gustatory: tastes, flavors

**Example**:
```
Weak: The room was old.

Strong: Dust motes danced in slanted sunlight, and the air smelled of aged paper and mildew. Floorboards creaked underfoot.
```

## Paragraph Structure

### Paragraph Length
Vary paragraph length for pacing and emphasis.

**Short Paragraphs** (1-3 sentences):
- Emphasize key points
- Create urgency or tension
- Transition between scenes
- Deliver impact

**Medium Paragraphs** (4-7 sentences):
- Standard narrative flow
- Develop ideas fully
- Balance description and action
- Maintain steady pacing

**Long Paragraphs** (8+ sentences):
- Deep description
- Complex arguments
- Slow pacing deliberately
- Immersive world-building

### Paragraph Transitions

**Transition Types**:
- **Additive**: furthermore, moreover, additionally, also
- **Contrasting**: however, nevertheless, on the other hand, yet
- **Causal**: therefore, thus, consequently, as a result
- **Temporal**: meanwhile, later, subsequently, before
- **Example**: for instance, specifically, to illustrate

**Smooth Transitions**:
- Echo final word/idea of previous paragraph
- Use transitional phrases
- Maintain chronological flow
- Signal shifts explicitly

## Common Style Issues

### 1. Passive Voice Overuse

**Problem**:
```
The documents were examined by Anna. A decision was made.
```

**Fix**:
```
Anna examined the documents. She decided.
```

**When Passive is Acceptable**:
- Actor unknown: "The window was broken"
- Actor unimportant: "Votes were counted"
- Emphasize receiver: "The city was destroyed"

### 2. Weak Verbs

**Problem**:
```
Anna was running quickly. She made a decision.
```

**Fix**:
```
Anna sprinted. She decided.
```

**Weak Verb List**:
- is/was/were (to be)
- has/have/had (to have)
- do/does/did (to do)
- make/makes/made (combined with noun → use verb)

### 3. Filter Words

**Problem**:
```
Anna saw the man enter. She felt afraid. She heard footsteps.
```

**Fix** (in close POV):
```
The man entered. Fear gripped her. Footsteps echoed.
```

**Filter Words to Reduce**:
- saw, watched, observed
- heard, listened
- felt, sensed
- thought, wondered, realized
- knew, understood

### 4. Clichés and Overused Phrases

**Common Clichés**:
- "crystal clear"
- "avoid like the plague"
- "tried and true"
- "at the end of the day"
- "think outside the box"

**Fix**: Rewrite in fresh, specific language.

### 5. Adverb Overuse

**Problem**:
```
She ran quickly. He spoke quietly. They laughed loudly.
```

**Fix**:
```
She sprinted. He whispered. They roared with laughter.
```

**When Adverbs Work**:
- Modify unusually: "walked slowly" (when speed matters)
- Create specific meaning: "almost", "only", "never"
- Qualify degree: "extremely", "barely", "completely"

## Dialogue Craft

### Dialogue Tags

**Simple Tags** (prefer):
- said, asked, replied
- Invisible to readers
- Don't distract from content

**Action Tags** (when needed):
```
"We need to leave." Anna grabbed her coat.
```

**Avoid Fancy Tags**:
- "expostulated", "ejaculated", "opined"
- "smiled" (can't smile words)
- Adverb-heavy: "said angrily", "replied sarcastically"

### Subtext
Let dialogue imply more than it states.

**On-the-Nose** (weak):
```
"I'm angry at you because you lied," Anna said.
```

**Subtext** (stronger):
```
"We're fine." Anna turned away, arms crossed.
```

### Natural Speech Patterns

**Real Speech Includes**:
- Contractions: "don't" not "do not" (usually)
- Fragments: "Later."
- Interruptions: "But I—"
- Repetition: "I'm sorry. I'm so sorry."
- Filler (sparingly): "um", "well", "you know"

**Balance**:
- Clean enough to read easily
- Messy enough to feel real

## Style Consistency Verification

### Voice Profile Matching

From BRD voice profile, verify each section matches:

**Formal vs. Informal**:
- Formal: Complete sentences, no contractions, precise vocabulary
- Informal: Fragments, contractions, conversational tone

**Vocabulary Level**:
- Simple: Common words, short sentences
- Moderate: Mix of common and sophisticated words
- Complex: Technical terms, long sentences, abstract concepts

**Sentence Complexity**:
- Simple: Subject-verb-object, few clauses
- Moderate: Mix of simple and complex
- Complex: Multiple clauses, subordination, embedding

### Style Analysis Pattern

For each section:
1. **Count sentence lengths** → verify distribution
2. **Identify sentence openings** → verify variety
3. **Scan for weak verbs** → flag for replacement
4. **Check adverb frequency** → warn if excessive
5. **Analyze dialogue tags** → simplify if fancy
6. **Count passive constructions** → reduce if overused

### Automated Style Checks

```
Section: chapter-3-section-2
Words: 842
Sentences: 47
Avg sentence length: 17.9 words ✓

Sentence length distribution:
- Short (< 10): 12 (26%) ✓
- Medium (10-20): 23 (49%) ✓
- Long (> 20): 12 (26%) ✓

Issues flagged:
- Passive voice: 8 instances (17%) ⚠ (target: < 10%)
- Adverbs: 15 instances (1.8%) ⚠ (target: < 1%)
- Filter words: 6 instances ⚠
- Weak verbs: 11 instances ⚠

Suggestions:
1. Reduce passive voice (8 instances)
2. Replace weak verbs (11 instances)
3. Cut unnecessary adverbs (15 instances)
4. Remove filter words (6 instances)
```

## Line Editing Workflow

### Step 1: First Pass — Big Issues
- Confusing sentences
- Major clarity problems
- Structural paragraph issues
- Missing transitions

### Step 2: Second Pass — Precision
- Word choice
- Verb strength
- Specificity
- Sensory details

### Step 3: Third Pass — Flow
- Sentence variety
- Rhythm
- Paragraph length
- Transitions

### Step 4: Fourth Pass — Polish
- Cut excess words
- Simplify complex phrases
- Smooth awkward constructions
- Final clarity check

## Genre-Specific Style Notes

### Literary Fiction
- Emphasis on language beauty
- Metaphor and imagery
- Varied sentence structure
- Internal thought and reflection

### Thriller
- Short, punchy sentences in action
- Sensory immediacy
- Present tense common
- Fast pacing

### Nonfiction
- Clear, direct language
- Defined terms
- Logical flow
- Evidence-based claims

### Historical Fiction
- Period-appropriate language (balanced)
- Sensory detail for immersion
- Avoid anachronisms
- Authentic dialogue (readable)

## Best Practices

1. **Read aloud**: Catches awkward rhythm and unclear phrasing
2. **Vary deliberately**: Monotony bores readers
3. **Cut ruthlessly**: Every word should earn its place
4. **Preserve voice**: Don't over-edit personality out
5. **Check consistency**: Match BRD voice profile
6. **Use strong verbs**: Action verbs > weak verbs + adverbs
7. **Show, don't filter**: Direct experience > "she saw/felt/heard"
8. **Trust reader intelligence**: Avoid over-explanation
