#!/usr/bin/env python3
"""
manuscript_writer.py - Manuscript file output handler for Bookstrap

Handles writing manuscript content to markdown files with:
- Frontmatter metadata (YAML)
- Chapter numbering and formatting
- Scene breaks and formatting
- File organization (chapters/, drafts/, etc.)
- Atomic file updates

Usage:
    from manuscript_writer import ManuscriptWriter, write_chapter

    # Initialize writer
    writer = ManuscriptWriter(project_root="./my-novel")

    # Write chapter
    writer.write_chapter(
        chapter_num=3,
        title="The Revelation",
        content="Chapter content here...",
        metadata={'wordcount': 3500, 'status': 'draft'}
    )

    # Write scene
    writer.write_scene(
        chapter_num=3,
        scene_num=2,
        content="Scene content..."
    )
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import re


class ManuscriptWriterError(Exception):
    """Raised when manuscript writing fails."""
    pass


class ManuscriptWriter:
    """
    Manuscript file output handler with atomic writes and metadata support.
    """

    def __init__(self, project_root: str = '.', config: Optional[Dict] = None):
        """
        Initialize manuscript writer.

        Args:
            project_root: Root directory for project
            config: Optional configuration dictionary
        """
        self.root = Path(project_root)
        self.config = config or {}

        # Default directories
        self.chapters_dir = self.root / 'chapters'
        self.drafts_dir = self.root / 'drafts'
        self.scenes_dir = self.root / 'scenes'

        # Create directories if they don't exist
        self._ensure_directories()

    def _ensure_directories(self):
        """Create manuscript directories if they don't exist."""
        for directory in [self.chapters_dir, self.drafts_dir, self.scenes_dir]:
            directory.mkdir(parents=True, exist_ok=True)

    def _format_frontmatter(self, metadata: Dict[str, Any]) -> str:
        """
        Format metadata as YAML frontmatter.

        Args:
            metadata: Dictionary of metadata

        Returns:
            Formatted YAML frontmatter string
        """
        lines = ['---']

        for key, value in metadata.items():
            if isinstance(value, str):
                # Quote strings with special characters
                if ':' in value or '#' in value:
                    value = f'"{value}"'
            elif isinstance(value, list):
                # Format lists
                lines.append(f'{key}:')
                for item in value:
                    lines.append(f'  - {item}')
                continue

            lines.append(f'{key}: {value}')

        lines.append('---')
        return '\n'.join(lines)

    def _atomic_write(self, file_path: Path, content: str):
        """
        Atomically write file using temp file and rename.

        This prevents partial writes in case of errors.

        Args:
            file_path: Destination file path
            content: Content to write
        """
        # Create temp file in same directory (for atomic rename)
        temp_fd, temp_path = tempfile.mkstemp(
            dir=file_path.parent,
            prefix='.tmp_',
            suffix='.md'
        )

        try:
            # Write to temp file
            with os.fdopen(temp_fd, 'w', encoding='utf-8') as f:
                f.write(content)

            # Atomic rename
            shutil.move(temp_path, file_path)

        except Exception as e:
            # Clean up temp file on error
            try:
                os.unlink(temp_path)
            except:
                pass
            raise ManuscriptWriterError(f"Failed to write {file_path}: {e}")

    def write_chapter(self, chapter_num: int, title: str, content: str,
                     metadata: Optional[Dict[str, Any]] = None,
                     draft: bool = False) -> Path:
        """
        Write chapter to markdown file.

        Args:
            chapter_num: Chapter number
            title: Chapter title
            content: Chapter content
            metadata: Optional metadata dictionary
            draft: Whether to write to drafts directory

        Returns:
            Path to written file

        Example:
            writer.write_chapter(3, "The Revelation", chapter_content,
                               metadata={'wordcount': 3500, 'status': 'draft'})
        """
        # Build metadata
        meta = metadata or {}
        meta.update({
            'chapter': chapter_num,
            'title': title,
            'type': 'chapter',
            'updated': datetime.utcnow().isoformat() + 'Z'
        })

        # Format document
        frontmatter = self._format_frontmatter(meta)
        document = f"{frontmatter}\n\n# Chapter {chapter_num}: {title}\n\n{content}\n"

        # Determine file path
        filename = f"chapter-{chapter_num:02d}.md"
        if draft:
            file_path = self.drafts_dir / filename
        else:
            file_path = self.chapters_dir / filename

        # Write atomically
        self._atomic_write(file_path, document)

        return file_path

    def write_scene(self, chapter_num: int, scene_num: int, content: str,
                   metadata: Optional[Dict[str, Any]] = None) -> Path:
        """
        Write scene to markdown file.

        Scenes are stored separately and can be combined into chapters.

        Args:
            chapter_num: Chapter number
            scene_num: Scene number within chapter
            content: Scene content
            metadata: Optional metadata

        Returns:
            Path to written file

        Example:
            writer.write_scene(3, 2, scene_content)
        """
        # Build metadata
        meta = metadata or {}
        meta.update({
            'chapter': chapter_num,
            'scene': scene_num,
            'type': 'scene',
            'updated': datetime.utcnow().isoformat() + 'Z'
        })

        # Format document
        frontmatter = self._format_frontmatter(meta)
        document = f"{frontmatter}\n\n{content}\n"

        # Scene file path
        scene_dir = self.scenes_dir / f"chapter-{chapter_num:02d}"
        scene_dir.mkdir(parents=True, exist_ok=True)
        file_path = scene_dir / f"scene-{scene_num:02d}.md"

        # Write atomically
        self._atomic_write(file_path, document)

        return file_path

    def combine_scenes(self, chapter_num: int, title: str,
                      scene_nums: Optional[List[int]] = None) -> Path:
        """
        Combine scenes into a chapter file.

        Args:
            chapter_num: Chapter number
            title: Chapter title
            scene_nums: Optional list of scene numbers (defaults to all)

        Returns:
            Path to combined chapter file

        Example:
            writer.combine_scenes(3, "The Revelation", scene_nums=[1, 2, 3])
        """
        scene_dir = self.scenes_dir / f"chapter-{chapter_num:02d}"

        if not scene_dir.exists():
            raise ManuscriptWriterError(f"No scenes found for chapter {chapter_num}")

        # Get scene files
        if scene_nums:
            scene_files = [scene_dir / f"scene-{num:02d}.md" for num in scene_nums]
        else:
            scene_files = sorted(scene_dir.glob("scene-*.md"))

        # Read and combine scenes
        scenes_content = []
        for scene_file in scene_files:
            if not scene_file.exists():
                raise ManuscriptWriterError(f"Scene file not found: {scene_file}")

            with open(scene_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Strip frontmatter from scenes
            content = re.sub(r'^---\n.*?\n---\n\n', '', content, flags=re.DOTALL)
            scenes_content.append(content.strip())

        # Join with scene breaks
        combined_content = '\n\n* * *\n\n'.join(scenes_content)

        # Write as chapter
        return self.write_chapter(chapter_num, title, combined_content)

    def read_chapter(self, chapter_num: int, draft: bool = False) -> Dict[str, Any]:
        """
        Read chapter file and parse frontmatter.

        Args:
            chapter_num: Chapter number
            draft: Whether to read from drafts directory

        Returns:
            Dictionary with 'metadata' and 'content' keys

        Example:
            chapter = writer.read_chapter(3)
            print(chapter['metadata']['title'])
            print(chapter['content'])
        """
        filename = f"chapter-{chapter_num:02d}.md"
        if draft:
            file_path = self.drafts_dir / filename
        else:
            file_path = self.chapters_dir / filename

        if not file_path.exists():
            raise ManuscriptWriterError(f"Chapter file not found: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse frontmatter
        match = re.match(r'^---\n(.*?)\n---\n\n(.*)$', content, re.DOTALL)
        if match:
            frontmatter_text = match.group(1)
            body = match.group(2)

            # Simple YAML parsing (for basic key: value pairs)
            metadata = {}
            for line in frontmatter_text.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    metadata[key.strip()] = value.strip()

            return {
                'metadata': metadata,
                'content': body
            }
        else:
            # No frontmatter
            return {
                'metadata': {},
                'content': content
            }


def write_chapter(chapter_num: int, title: str, content: str,
                 project_root: str = '.', metadata: Optional[Dict] = None) -> Path:
    """
    Convenience function for writing a chapter.

    Args:
        chapter_num: Chapter number
        title: Chapter title
        content: Chapter content
        project_root: Project root directory
        metadata: Optional metadata

    Returns:
        Path to written file

    Example:
        write_chapter(3, "The Revelation", chapter_content)
    """
    writer = ManuscriptWriter(project_root)
    return writer.write_chapter(chapter_num, title, content, metadata)


def main():
    """CLI interface for manuscript writer."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Manuscript file output handler',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Write chapter from file
  python manuscript_writer.py --chapter 3 --title "The Revelation" --file draft.md

  # Write chapter from stdin
  cat content.md | python manuscript_writer.py --chapter 3 --title "Title" --stdin

  # Combine scenes
  python manuscript_writer.py --combine 3 --title "Title" --scenes 1 2 3
        """
    )

    parser.add_argument(
        '--chapter',
        type=int,
        help='Chapter number'
    )

    parser.add_argument(
        '--title',
        help='Chapter title'
    )

    parser.add_argument(
        '--file',
        help='Content file to read'
    )

    parser.add_argument(
        '--stdin',
        action='store_true',
        help='Read content from stdin'
    )

    parser.add_argument(
        '--draft',
        action='store_true',
        help='Write to drafts directory'
    )

    parser.add_argument(
        '--combine',
        type=int,
        help='Combine scenes for chapter number'
    )

    parser.add_argument(
        '--scenes',
        nargs='+',
        type=int,
        help='Scene numbers to combine'
    )

    parser.add_argument(
        '--project',
        default='.',
        help='Project root directory (default: .)'
    )

    args = parser.parse_args()

    try:
        writer = ManuscriptWriter(args.project)

        if args.combine:
            # Combine scenes
            if not args.title:
                print("Error: --title required for combining scenes", file=sys.stderr)
                return 1

            file_path = writer.combine_scenes(args.combine, args.title, args.scenes)
            print(f"Combined scenes into {file_path}", file=sys.stderr)

        elif args.chapter and args.title:
            # Write chapter
            if args.stdin:
                content = sys.stdin.read()
            elif args.file:
                with open(args.file, 'r', encoding='utf-8') as f:
                    content = f.read()
            else:
                print("Error: --file or --stdin required", file=sys.stderr)
                return 1

            file_path = writer.write_chapter(args.chapter, args.title, content, draft=args.draft)
            print(f"Wrote chapter to {file_path}", file=sys.stderr)

        else:
            parser.print_help()
            return 1

        return 0

    except ManuscriptWriterError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
