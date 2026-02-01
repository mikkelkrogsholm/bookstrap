# Technical Writing Genre Writing Skill

## Purpose
Guide writers in creating clear, accurate technical documentation and educational content that effectively teaches complex topics.

## Genre Conventions and Reader Expectations

### Core Elements
- **Clarity above all**: Precise, unambiguous language
- **Accuracy**: Technically correct information verified by experts
- **Completeness**: All necessary information included
- **Accessibility**: Appropriate for target audience's knowledge level
- **Structure**: Logical organization with clear navigation
- **Examples**: Concrete illustrations of abstract concepts
- **Actionability**: Readers can apply what they learn

### Reader Expectations
- Quick access to needed information
- Step-by-step instructions when appropriate
- Accurate, tested procedures and code samples
- Clear prerequisite knowledge stated upfront
- Visual aids (diagrams, screenshots, code blocks)
- Consistent terminology and formatting
- Searchable/scannable structure (headings, lists, tables)
- Troubleshooting guidance for common issues

### Types of Technical Writing
- **API documentation**: Reference for developers using software interfaces
- **User manuals**: Instructions for end users of products
- **Tutorial/how-to guides**: Step-by-step teaching materials
- **Technical reports**: Analysis, research findings, specifications
- **White papers**: In-depth exploration of technical topics
- **Knowledge base articles**: Support documentation for common issues
- **System documentation**: Architecture, design decisions, maintenance

## Pacing Patterns Specific to Technical Writing

### Information Architecture
- **Task-based organization**: Group by what user wants to accomplish
- **Concept-procedure-reference**: Explain what it is, how to do it, quick lookup
- **Progressive disclosure**: Simple overview → detailed explanation → advanced topics
- **Modular structure**: Self-contained sections that can be read independently

### Cognitive Load Management
- **Chunking**: Break information into digestible pieces
- **White space**: Visual breathing room prevents overwhelm
- **One topic per section**: Clear focus reduces mental switching
- **Building complexity**: Start simple, layer in advanced concepts
- **Summaries**: Recap key points before moving to next topic

### Pacing Guidelines
- Introduction: Context and scope (why read this)
- Prerequisites: Required knowledge stated upfront
- Core content: Logical progression from foundational to advanced
- Examples early and often: Concrete before abstract
- Breathing room: Don't pack too much into one section
- Summaries/next steps: Clear transitions between major sections

## Voice and Tone Guidelines

### Voice Characteristics
- **Active voice**: "Click the button" not "The button should be clicked"
- **Second person**: "You will configure..." (direct address)
- **Present tense**: "The function returns..." not "The function will return..."
- **Direct and concise**: Eliminate unnecessary words
- **Objective**: Avoid opinion unless explicitly analysis/recommendation section

### Tone Spectrum by Audience
- **Developer documentation**: Professional, assumes technical competence
- **User guides**: Friendly but not condescending, patient
- **Expert analysis**: Authoritative, precise, academic when appropriate
- **Tutorial content**: Encouraging, supportive, anticipates frustration
- **Internal documentation**: Can be more casual if team culture permits

### Writing Principles
1. **Clarity over cleverness**: No jokes or puns that obscure meaning
2. **Precision**: Use exact technical terms, define them on first use
3. **Consistency**: Same term for same concept throughout
4. **Simplicity**: Simplest words that accurately convey meaning
5. **Respect**: Never condescend to reader or assume they're stupid
6. **Honesty**: Admit limitations, unknowns, or workarounds

### Common Voice Pitfalls
- Using "we" ambiguously (we the authors? we the users? we the software?)
- Future tense ("this will allow you to...") instead of present
- Passive voice hiding the actor ("errors are logged" - by what?)
- Anthropomorphizing software ("the system thinks...")
- Apologetic tone ("simply," "just," "obviously")
- Unnecessary conversational filler

## Examples and Illustration

### Types of Examples

#### Code Examples
- **Minimal working example**: Simplest code that demonstrates concept
- **Complete example**: Full, runnable code including setup/teardown
- **Real-world example**: Authentic use case, even if more complex
- **Anti-pattern**: What NOT to do (clearly labeled)

#### Example Best Practices
- Test every code example (automate testing if possible)
- Show expected output/result
- Explain what the example demonstrates
- Keep examples focused (one concept at a time)
- Use realistic variable names and data
- Include comments explaining non-obvious parts
- Provide full context (imports, dependencies, setup)

### Visual Aids
- **Diagrams**: Architecture, workflows, relationships
- **Screenshots**: UI instructions, verification steps
- **Tables**: Comparison of options, reference information
- **Flowcharts**: Decision trees, process flows
- **Code syntax highlighting**: Improves scannability

### When to Use Examples
- After introducing new concept (show concrete instance)
- Before complex explanation (ground in specific case)
- In troubleshooting (show problem and solution)
- When multiple approaches possible (compare/contrast)
- Throughout long sections (maintain engagement)

## Structure Patterns

### Document-Level Structure

#### API Reference
1. Overview (what this API does)
2. Authentication/setup
3. Endpoints/methods (alphabetical or grouped by function)
4. Request/response formats
5. Error codes
6. Rate limits/constraints
7. Examples
8. Changelog

#### Tutorial/How-To
1. What you'll learn (learning objectives)
2. Prerequisites
3. Estimated time
4. Step-by-step instructions
5. Verification/testing
6. Troubleshooting
7. Next steps/related topics

#### Conceptual Documentation
1. Introduction (what problem this solves)
2. Key concepts and terminology
3. How it works (architecture/theory)
4. When to use (and when not to)
5. Examples
6. Best practices
7. Common pitfalls
8. Advanced topics
9. Further reading

### Section-Level Structure

#### Clear Headings
- Descriptive, not clever ("Installing Dependencies" not "Getting Started")
- Parallel structure (all gerunds or all nouns)
- Hierarchical (H1 > H2 > H3, skip no levels)
- Scannable (reader can find topic quickly)

#### Effective Paragraphs
- Topic sentence states main point
- 3-5 sentences maximum
- One idea per paragraph
- White space between paragraphs

#### Lists and Tables
- Use bulleted lists for unordered items
- Use numbered lists for sequences/procedures
- Use tables for structured data comparison
- Keep list items parallel in structure
- Don't overuse lists (variation maintains interest)

## Research Requirements

### Technical Accuracy
- **Subject matter experts**: Have experts review for accuracy
- **Hands-on testing**: Actually perform all procedures you document
- **Version specificity**: Document exact versions of software/tools
- **Current information**: Verify information is up-to-date
- **Edge cases**: Research known issues, limitations, workarounds

### Audience Research
- **Knowledge level**: What can you assume they know?
- **Goals**: What are they trying to accomplish?
- **Context**: How will they use this documentation?
- **Pain points**: What confuses similar users?
- **Vocabulary**: What terms do they use vs. what you use?

### Competitive Research
- Study excellent documentation in your field
- Note what makes it effective
- Identify gaps in existing documentation
- Learn standard conventions and patterns
- Don't copy, but understand best practices

### Testing and Validation
- **Technical review**: Experts verify accuracy
- **User testing**: Watch target users try to follow your documentation
- **Clarity review**: Editor checks for clear writing
- **Consistency check**: Verify terminology, formatting, style
- **Link checking**: Ensure all references work
- **Code testing**: Run all examples to verify they work

## Quality Checklist

### Content Quality
- [ ] Information is technically accurate
- [ ] All code examples tested and working
- [ ] Prerequisites clearly stated
- [ ] Scope defined (what this covers and doesn't)
- [ ] Key concepts defined before use
- [ ] Common use cases covered
- [ ] Edge cases and limitations documented
- [ ] Troubleshooting guidance included
- [ ] Related topics linked

### Clarity and Usability
- [ ] Target audience clearly defined
- [ ] Appropriate knowledge level maintained
- [ ] Active voice used throughout
- [ ] Present tense used consistently
- [ ] Technical terms defined on first use
- [ ] Ambiguity eliminated
- [ ] Steps are clear and sequential
- [ ] Examples illustrate key points
- [ ] Visual aids support understanding

### Structure and Organization
- [ ] Logical flow from simple to complex
- [ ] Headings are descriptive and hierarchical
- [ ] Information easy to scan and find
- [ ] Table of contents provided (for longer docs)
- [ ] Consistent formatting throughout
- [ ] Related information grouped together
- [ ] Clear transitions between sections
- [ ] Summary or next steps at end

### Technical Elements
- [ ] Code properly formatted and highlighted
- [ ] Screenshots/images are clear and current
- [ ] Diagrams accurately represent concepts
- [ ] Links work and point to correct resources
- [ ] Version numbers specified
- [ ] Platform/environment requirements stated
- [ ] Dependencies listed completely
- [ ] Warnings/cautions clearly marked

### Style and Tone
- [ ] Voice is consistent throughout
- [ ] Tone appropriate to audience
- [ ] Language is concise (no unnecessary words)
- [ ] Terminology used consistently
- [ ] Gender-neutral language used
- [ ] No condescending or apologetic language
- [ ] Cultural sensitivity maintained
- [ ] Accessibility considered (alt text, clear language)

### Completeness
- [ ] All steps included (no assumed knowledge gaps)
- [ ] Expected outcomes stated
- [ ] Error messages explained
- [ ] Alternative approaches mentioned when relevant
- [ ] Limitations and constraints documented
- [ ] Update date/version documented
- [ ] Author or owner identified
- [ ] Feedback mechanism provided

### Maintainability
- [ ] Source files organized logically
- [ ] Version controlled
- [ ] Review schedule established
- [ ] Deprecation notices for outdated content
- [ ] Change log maintained
- [ ] Style guide followed
- [ ] Templates used consistently
- [ ] Reviewers identified for future updates

## Additional Resources

### Style Guides
- Google Developer Documentation Style Guide
- Microsoft Writing Style Guide
- Apple Style Guide
- Chicago Manual of Style (for general writing principles)
- Write the Docs community resources

### Tools
- **Documentation generators**: Sphinx, MkDocs, Docusaurus, JSDoc
- **Diagram tools**: Mermaid, draw.io, Lucidchart, PlantUML
- **Screenshot tools**: Snagit, CloudApp, built-in OS tools
- **Linters**: Vale, alex, write-good
- **Version control**: Git for tracking changes
- **Collaborative editing**: Google Docs, Notion, Confluence

### Learning Resources
- "The Product is Docs" by Christopher Gales and the Splunk team
- "Docs for Developers" by Jared Bhatti et al.
- "Every Page is Page One" by Mark Baker
- "The Art of Explanation" by Lee LeFever
- Write the Docs conferences and community
- Technical Writing courses (Google, Coursera)

### Accessibility Resources
- Web Content Accessibility Guidelines (WCAG)
- Plain Language guidelines (plainlanguage.gov)
- Hemingway Editor (readability checking)
- Screen reader testing
- Color contrast checkers

### Community and Support
- Write the Docs community (Slack, forum, conferences)
- Stack Overflow Documentation (lessons learned)
- Technical writer professional associations
- Open source documentation projects (contribute and learn)
