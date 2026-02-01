#!/usr/bin/env python3
"""
Natural Language Query Parser

Converts natural language questions into SurrealDB queries.
Enhanced version for /bookstrap-query command.
"""

import re
import json
from typing import Dict, List, Any, Tuple, Optional
from logger import get_logger

logger = get_logger(__name__)


class NLQueryParser:
    """Parse natural language queries into structured database queries"""

    def __init__(self):
        # Query intent patterns
        self.intent_patterns = {
            'character_info': [
                r'(?:who|what) (?:is|was) (.+?)\?',
                r'tell me about (.+)',
                r'information (?:on|about) (.+)',
                r'describe (.+)',
            ],
            'character_relationships': [
                r'(?:who|what) (?:does|did) (.+?) know',
                r'(.+?)(?:\'s| ) relationships?',
                r'(?:how (?:does|did)|what\'s the relationship between) (.+?) (?:and|with) (.+)',
            ],
            'timeline': [
                r'when (?:did|does) (.+?) (?:happen|occur)',
                r'what happened (?:in|during|at) (.+)',
                r'timeline (?:of|for) (.+)',
                r'events? (?:in|during) (.+)',
            ],
            'location_info': [
                r'where (?:is|was) (.+?)\?',
                r'(?:describe|what is) the (?:location|place) (.+)',
            ],
            'concept_search': [
                r'what (?:is|are) (.+?)\?',
                r'explain (.+)',
                r'concept (?:of|about) (.+)',
            ],
            'source_coverage': [
                r'(?:what )?sources? (?:on|about|for) (.+)',
                r'(?:do (?:we|i) have|find) (?:information|sources) (?:on|about) (.+)',
                r'coverage (?:of|for) (.+)',
            ],
            'semantic_search': [
                r'find (?:passages?|sections?|content) (?:about|on|related to) (.+)',
                r'search (?:for )?(.+)',
                r'similar to (.+)',
            ]
        }

        # Entity type detection
        self.entity_indicators = {
            'character': ['who', 'person', 'character', 'protagonist', 'villain'],
            'location': ['where', 'place', 'location', 'city', 'country'],
            'event': ['when', 'what happened', 'event', 'incident', 'timeline'],
            'concept': ['what is', 'explain', 'concept', 'idea', 'theory'],
        }

    def parse(self, query: str) -> Dict[str, Any]:
        """
        Parse natural language query into structured form.

        Args:
            query: Natural language question

        Returns:
            Dictionary with intent, entities, and suggested SurrealQL query
        """
        logger.info(f"Parsing query: {query}")

        query_lower = query.lower().strip()

        # Detect intent
        intent, matches = self._detect_intent(query_lower)

        # Extract entities
        entities = self._extract_entities(query, matches)

        # Detect entity type
        entity_type = self._detect_entity_type(query_lower)

        # Build SurrealQL query
        surql_query = self._build_query(intent, entity_type, entities)

        result = {
            'original_query': query,
            'intent': intent,
            'entity_type': entity_type,
            'entities': entities,
            'surql_query': surql_query,
            'query_type': self._determine_query_type(intent)
        }

        logger.info(f"Parsed query - Intent: {intent}, Type: {entity_type}")

        return result

    def _detect_intent(self, query: str) -> Tuple[str, List[str]]:
        """Detect query intent from patterns"""

        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, query, re.IGNORECASE)
                if match:
                    return intent, list(match.groups())

        # Default to semantic search
        return 'semantic_search', [query]

    def _extract_entities(self, query: str, matches: List[str]) -> List[str]:
        """Extract entity names from matched groups"""

        entities = []

        for match in matches:
            if match:
                # Clean up the match
                entity = match.strip().strip('?.,!')

                # Remove common question words
                entity = re.sub(r'^(the|a|an) ', '', entity, flags=re.IGNORECASE)

                entities.append(entity)

        return entities

    def _detect_entity_type(self, query: str) -> Optional[str]:
        """Detect what type of entity is being queried"""

        for entity_type, indicators in self.entity_indicators.items():
            for indicator in indicators:
                if indicator in query:
                    return entity_type

        return None

    def _build_query(
        self,
        intent: str,
        entity_type: Optional[str],
        entities: List[str]
    ) -> str:
        """Build SurrealQL query based on intent and entities"""

        if intent == 'character_info' and entities:
            entity_name = entities[0]
            return f"""
SELECT
    name,
    description,
    status,
    ->knows->character.name as relationships,
    <-appears_in<-section.content as appearances
FROM character
WHERE name CONTAINS '{entity_name}'
LIMIT 5;
"""

        elif intent == 'character_relationships' and len(entities) >= 1:
            entity_name = entities[0]
            return f"""
SELECT
    name,
    ->knows->character.name as knows,
    ->knows->character.description as relationship_details
FROM character
WHERE name CONTAINS '{entity_name}';
"""

        elif intent == 'timeline' and entities:
            context = entities[0]
            return f"""
SELECT
    name,
    description,
    sequence,
    date
FROM event
WHERE name CONTAINS '{context}' OR description CONTAINS '{context}'
ORDER BY sequence ASC;
"""

        elif intent == 'location_info' and entities:
            location = entities[0]
            return f"""
SELECT
    name,
    description,
    introduced,
    first_appearance_sequence,
    <-located_in<-section.content as used_in
FROM location
WHERE name CONTAINS '{location}'
LIMIT 5;
"""

        elif intent == 'concept_search' and entities:
            concept = entities[0]
            return f"""
SELECT
    name,
    description,
    <-supports<-source.title as supported_by_sources
FROM concept
WHERE name CONTAINS '{concept}' OR description CONTAINS '{concept}'
LIMIT 10;
"""

        elif intent == 'source_coverage' and entities:
            topic = entities[0]
            return f"""
SELECT
    title,
    source_type,
    reliability,
    ->supports->concept.name as concepts
FROM source
WHERE content CONTAINS '{topic}'
OR title CONTAINS '{topic}'
ORDER BY reliability DESC
LIMIT 10;
"""

        elif intent == 'semantic_search':
            # For semantic search, we need embedding-based query
            search_term = entities[0] if entities else 'general query'
            return f"""
-- Note: This requires generating an embedding for the search term first
-- Then using vector similarity search

SELECT
    content,
    chapter,
    sequence,
    ->cites->source.title as sources
FROM [section, chunk]
WHERE embedding <|10|> $search_embedding
ORDER BY vector::similarity(embedding, $search_embedding) DESC
LIMIT 10;

-- Alternative text-based search:
SELECT content, chapter, sequence
FROM section
WHERE content CONTAINS '{search_term}'
LIMIT 10;
"""

        else:
            # Generic fallback
            search_term = entities[0] if entities else 'query'
            return f"""
SELECT * FROM [character, location, event, concept, source]
WHERE name CONTAINS '{search_term}'
OR description CONTAINS '{search_term}'
OR content CONTAINS '{search_term}'
LIMIT 20;
"""

    def _determine_query_type(self, intent: str) -> str:
        """Determine if query needs graph, semantic, or simple retrieval"""

        if intent in ['character_relationships']:
            return 'graph'
        elif intent in ['semantic_search']:
            return 'semantic'
        elif intent in ['timeline']:
            return 'temporal'
        else:
            return 'retrieval'

    def suggest_refinements(self, query_result: Dict[str, Any]) -> List[str]:
        """Suggest query refinements based on results"""

        suggestions = []

        intent = query_result.get('intent')
        entities = query_result.get('entities', [])

        if intent == 'semantic_search' and entities:
            suggestions.append(
                f"Try more specific search: 'find passages about {entities[0]} and [related topic]'"
            )
            suggestions.append(
                f"Or use entity search: 'who is {entities[0]}' if it's a person"
            )

        if intent == 'character_info' and entities:
            suggestions.append(
                f"For relationships: 'who does {entities[0]} know'"
            )
            suggestions.append(
                f"For timeline: 'when did {entities[0]} appear'"
            )

        if not entities:
            suggestions.append(
                "Be more specific - mention a character, location, event, or concept"
            )

        return suggestions


def main():
    """Example usage"""
    parser = NLQueryParser()

    test_queries = [
        "Who is Anna?",
        "What happened in 1943?",
        "Where is the safehouse?",
        "Tell me about wireless operator training",
        "Who does Erik know?",
        "Find passages about resistance networks",
        "What sources do we have on SOE training?",
        "When did the confrontation happen?",
    ]

    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"{'='*60}")

        result = parser.parse(query)

        print(f"Intent: {result['intent']}")
        print(f"Entity Type: {result['entity_type']}")
        print(f"Entities: {result['entities']}")
        print(f"Query Type: {result['query_type']}")
        print(f"\nSurrealQL:")
        print(result['surql_query'])

        suggestions = parser.suggest_refinements(result)
        if suggestions:
            print(f"\nRefinement suggestions:")
            for s in suggestions:
                print(f"  - {s}")


if __name__ == '__main__':
    main()
