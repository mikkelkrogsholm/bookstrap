#!/usr/bin/env python3
"""
Word Count Tracking System

Track word count progress across manuscript with goals and statistics.
"""

import json
import sys
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class WordCountTracker:
    """Track and analyze word count metrics"""

    def __init__(self, db_client: SurrealDBClient, config: Dict[str, Any]):
        self.db = db_client
        self.config = config
        self.target_word_count = config.get('manuscript', {}).get('target_word_count', 80000)

    def get_current_stats(self) -> Dict[str, Any]:
        """Get current word count statistics"""

        logger.info("Calculating word count statistics")

        stats = {
            'total_words': 0,
            'target_words': self.target_word_count,
            'progress_percentage': 0.0,
            'by_chapter': {},
            'by_status': {},
            'average_section_length': 0,
            'sections_completed': 0,
            'sections_remaining': 0
        }

        # Total word count
        total_query = "SELECT sum(word_count) as total FROM section"
        result = self.db.query(total_query)
        stats['total_words'] = int(result[0].get('total', 0)) if result else 0

        # Progress percentage
        if self.target_word_count > 0:
            stats['progress_percentage'] = (stats['total_words'] / self.target_word_count) * 100

        # By chapter
        chapter_query = """
        SELECT
            chapter,
            sum(word_count) as chapter_words,
            count() as sections
        FROM section
        GROUP BY chapter
        ORDER BY chapter
        """
        chapters = self.db.query(chapter_query) or []

        for ch in chapters:
            chapter_num = ch.get('chapter')
            stats['by_chapter'][chapter_num] = {
                'words': int(ch.get('chapter_words', 0)),
                'sections': ch.get('sections', 0)
            }

        # By status
        status_query = """
        SELECT
            status,
            sum(word_count) as status_words,
            count() as sections
        FROM section
        GROUP BY status
        """
        statuses = self.db.query(status_query) or []

        for st in statuses:
            status_name = st.get('status', 'unknown')
            stats['by_status'][status_name] = {
                'words': int(st.get('status_words', 0)),
                'sections': st.get('sections', 0)
            }

        # Average section length
        if stats['total_words'] > 0:
            total_sections = sum(s['sections'] for s in stats['by_status'].values())
            stats['average_section_length'] = stats['total_words'] // total_sections if total_sections > 0 else 0

        # Sections completed vs remaining
        stats['sections_completed'] = stats['by_status'].get('edited', {}).get('sections', 0)
        stats['sections_completed'] += stats['by_status'].get('draft', {}).get('sections', 0)
        stats['sections_remaining'] = stats['by_status'].get('pending', {}).get('sections', 0)

        return stats

    def get_progress_timeline(self, days: int = 30) -> List[Dict]:
        """Get word count progress over time"""

        # This would query a word_count_history table if implemented
        # Simplified version returns current snapshot

        return [{
            'date': datetime.now().isoformat(),
            'total_words': self.get_current_stats()['total_words']
        }]

    def estimate_completion(self) -> Dict[str, Any]:
        """Estimate completion date based on writing velocity"""

        stats = self.get_current_stats()

        # Get writing velocity (words per day)
        # This is simplified - actual implementation would track historical data
        velocity_query = """
        SELECT
            word_count,
            created_at
        FROM section
        WHERE status IN ['draft', 'edited']
        ORDER BY created_at DESC
        LIMIT 10
        """

        recent_sections = self.db.query(velocity_query) or []

        if len(recent_sections) < 2:
            return {
                'estimated_completion_date': None,
                'message': 'Insufficient data for estimation'
            }

        # Calculate average words per day (simplified)
        total_recent_words = sum(s.get('word_count', 0) for s in recent_sections)
        words_per_day = total_recent_words / 30  # Rough estimate

        remaining_words = stats['target_words'] - stats['total_words']

        if words_per_day > 0:
            days_to_completion = remaining_words / words_per_day
            completion_date = datetime.now() + timedelta(days=days_to_completion)

            return {
                'estimated_completion_date': completion_date.isoformat(),
                'days_remaining': int(days_to_completion),
                'words_per_day': int(words_per_day),
                'remaining_words': remaining_words
            }
        else:
            return {
                'estimated_completion_date': None,
                'message': 'No recent writing activity'
            }

    def format_stats_report(self) -> str:
        """Generate formatted word count report"""

        stats = self.get_current_stats()
        estimation = self.estimate_completion()

        lines = []
        lines.append("# Word Count Report\n")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Overall Progress
        lines.append("## Overall Progress\n")
        lines.append(f"- **Total Words:** {stats['total_words']:,}")
        lines.append(f"- **Target:** {stats['target_words']:,}")
        lines.append(f"- **Progress:** {stats['progress_percentage']:.1f}%")
        lines.append(f"- **Remaining:** {stats['target_words'] - stats['total_words']:,} words\n")

        # Progress bar
        progress = int(stats['progress_percentage'] / 2)
        bar = '█' * progress + '░' * (50 - progress)
        lines.append(f"```\n{bar} {stats['progress_percentage']:.1f}%\n```\n")

        # By Chapter
        lines.append("## By Chapter\n")
        for chapter, data in sorted(stats['by_chapter'].items()):
            lines.append(f"- **Chapter {chapter}:** {data['words']:,} words ({data['sections']} sections)")
        lines.append("")

        # By Status
        lines.append("## By Status\n")
        for status, data in stats['by_status'].items():
            lines.append(f"- **{status.title()}:** {data['words']:,} words ({data['sections']} sections)")
        lines.append("")

        # Statistics
        lines.append("## Statistics\n")
        lines.append(f"- **Average Section Length:** {stats['average_section_length']:,} words")
        lines.append(f"- **Sections Completed:** {stats['sections_completed']}")
        lines.append(f"- **Sections Remaining:** {stats['sections_remaining']}\n")

        # Estimation
        if estimation.get('estimated_completion_date'):
            lines.append("## Completion Estimate\n")
            lines.append(f"- **Estimated Completion:** {estimation['estimated_completion_date'][:10]}")
            lines.append(f"- **Days Remaining:** {estimation['days_remaining']}")
            lines.append(f"- **Current Velocity:** {estimation['words_per_day']:,} words/day")
            lines.append(f"- **Remaining Words:** {estimation['remaining_words']:,}\n")
        else:
            lines.append("## Completion Estimate\n")
            lines.append(f"- {estimation.get('message', 'Unable to estimate')}\n")

        return "\n".join(lines)


def main():
    """CLI interface"""
    import argparse
    from config_loader import load_config

    parser = argparse.ArgumentParser(description='Word Count Tracker')
    parser.add_argument('--report', action='store_true', help='Generate full report')
    parser.add_argument('--estimate', action='store_true', help='Show completion estimate')
    parser.add_argument('--output', help='Save report to file')

    args = parser.parse_args()

    config = load_config()
    db_client = SurrealDBClient(config)
    tracker = WordCountTracker(db_client, config)

    if args.report:
        report = tracker.format_stats_report()

        if args.output:
            with open(args.output, 'w') as f:
                f.write(report)
            print(f"Report saved to {args.output}")
        else:
            print(report)

    elif args.estimate:
        estimation = tracker.estimate_completion()

        if estimation.get('estimated_completion_date'):
            print(f"Estimated Completion: {estimation['estimated_completion_date'][:10]}")
            print(f"Days Remaining: {estimation['days_remaining']}")
            print(f"Words/Day: {estimation['words_per_day']:,}")
        else:
            print(estimation.get('message', 'Unable to estimate'))

    else:
        stats = tracker.get_current_stats()
        print(f"Total Words: {stats['total_words']:,} / {stats['target_words']:,}")
        print(f"Progress: {stats['progress_percentage']:.1f}%")


if __name__ == '__main__':
    main()
