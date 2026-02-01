#!/usr/bin/env python3
"""Content Similarity Detection - Detect duplicate or highly similar content"""

from typing import List, Dict, Tuple
from difflib import SequenceMatcher
from surreal_client import SurrealDBClient

class SimilarityDetector:
    def __init__(self, db_client: SurrealDBClient):
        self.db = db_client
        self.threshold = 0.75

    def find_similar_sections(self, threshold: float = 0.75) -> List[Tuple[Dict, Dict, float]]:
        """Find sections with similar content"""
        sections = self.db.query("SELECT id, content FROM section") or []
        similar = []

        for i, s1 in enumerate(sections):
            for s2 in sections[i+1:]:
                similarity = SequenceMatcher(None, s1['content'], s2['content']).ratio()
                if similarity >= threshold:
                    similar.append((s1, s2, similarity))

        return similar

if __name__ == '__main__':
    from config_loader import load_config
    config = load_config()
    db = SurrealDBClient(config)
    detector = SimilarityDetector(db)
    similar = detector.find_similar_sections()
    for s1, s2, sim in similar:
        print(f"Similarity: {sim:.0%} between {s1['id']} and {s2['id']}")
