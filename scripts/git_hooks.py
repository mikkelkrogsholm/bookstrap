#!/usr/bin/env python3
"""
git_hooks.py - Git auto-commit hook support for Bookstrap

Provides automated git commit hooks for content milestones:
- Auto-commit after chapter completion
- Auto-commit after entity extraction
- Auto-commit after research sessions
- Configurable commit message templates

Usage:
    from git_hooks import GitHooks, auto_commit

    # Initialize hooks
    hooks = GitHooks(config)

    # Auto-commit with context
    hooks.commit_chapter("chapter-03.md", "Complete chapter 3 draft")
    hooks.commit_entities("entities.json", "Extract entities from chapter 3")

    # Simple commit
    auto_commit("Update research notes", files=["notes.md"])
"""

import subprocess
import os
import sys
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime


class GitHooksError(Exception):
    """Raised when git operations fail."""
    pass


class GitHooks:
    """
    Git auto-commit hook manager for Bookstrap content workflow.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None,
                 repo_path: str = '.'):
        """
        Initialize git hooks.

        Args:
            config: Optional configuration dictionary
            repo_path: Path to git repository (default: current directory)
        """
        self.config = config or {}
        self.repo_path = Path(repo_path)
        self.enabled = self._is_git_enabled()

    def _is_git_enabled(self) -> bool:
        """Check if git auto-commit is enabled in config."""
        if not self.config:
            return True  # Default to enabled

        git_config = self.config.get('git', {})
        return git_config.get('auto_commit', True)

    def _run_git(self, *args, check: bool = True) -> subprocess.CompletedProcess:
        """
        Run git command.

        Args:
            *args: Git command arguments
            check: Whether to raise exception on failure

        Returns:
            CompletedProcess result

        Raises:
            GitHooksError: If command fails and check=True
        """
        cmd = ['git'] + list(args)

        try:
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=check
            )
            return result
        except subprocess.CalledProcessError as e:
            raise GitHooksError(f"Git command failed: {e.stderr}")

    def is_git_repo(self) -> bool:
        """Check if current directory is a git repository."""
        result = self._run_git('rev-parse', '--is-inside-work-tree', check=False)
        return result.returncode == 0

    def has_changes(self, files: Optional[List[str]] = None) -> bool:
        """
        Check if there are uncommitted changes.

        Args:
            files: Optional list of specific files to check

        Returns:
            True if there are changes
        """
        if not self.is_git_repo():
            return False

        if files:
            # Check specific files
            for file in files:
                result = self._run_git('status', '--porcelain', file, check=False)
                if result.stdout.strip():
                    return True
            return False
        else:
            # Check all files
            result = self._run_git('status', '--porcelain', check=False)
            return bool(result.stdout.strip())

    def add_files(self, files: List[str]):
        """
        Stage files for commit.

        Args:
            files: List of file paths to stage

        Raises:
            GitHooksError: If git add fails
        """
        if not files:
            return

        self._run_git('add', *files)

    def commit(self, message: str, files: Optional[List[str]] = None,
              co_author: str = "Claude Sonnet 4.5 <noreply@anthropic.com>") -> bool:
        """
        Create git commit with optional file staging.

        Args:
            message: Commit message
            files: Optional list of files to stage
            co_author: Co-author attribution

        Returns:
            True if commit was created, False if nothing to commit

        Raises:
            GitHooksError: If commit fails
        """
        if not self.enabled:
            return False

        if not self.is_git_repo():
            raise GitHooksError("Not a git repository")

        # Stage files if specified
        if files:
            self.add_files(files)

        # Check if there are changes to commit
        if not self.has_changes():
            return False

        # Build commit message with co-author
        full_message = f"{message}\n\nCo-Authored-By: {co_author}"

        # Create commit
        self._run_git('commit', '-m', full_message)
        return True

    def commit_chapter(self, chapter_file: str, title: str,
                      chapter_num: Optional[int] = None) -> bool:
        """
        Auto-commit chapter completion.

        Args:
            chapter_file: Path to chapter file
            title: Chapter title
            chapter_num: Optional chapter number

        Returns:
            True if commit was created

        Example:
            hooks.commit_chapter("chapter-03.md", "The Revelation", 3)
        """
        if chapter_num:
            message = f"feat(chapter-{chapter_num:02d}): Complete '{title}'"
        else:
            message = f"feat(chapter): Complete '{title}'"

        return self.commit(message, files=[chapter_file])

    def commit_entities(self, entity_file: str, source: str) -> bool:
        """
        Auto-commit entity extraction.

        Args:
            entity_file: Path to entities JSON file
            source: Source document name

        Returns:
            True if commit was created

        Example:
            hooks.commit_entities("entities.json", "chapter-03.md")
        """
        message = f"data(entities): Extract entities from {source}"
        return self.commit(message, files=[entity_file])

    def commit_research(self, research_files: List[str], topic: str) -> bool:
        """
        Auto-commit research session.

        Args:
            research_files: List of research files
            topic: Research topic

        Returns:
            True if commit was created

        Example:
            hooks.commit_research(["sources.md", "notes.md"], "Lyon resistance")
        """
        message = f"research({topic}): Add research notes and sources"
        return self.commit(message, files=research_files)

    def commit_outline(self, outline_file: str, project_name: str) -> bool:
        """
        Auto-commit outline creation/update.

        Args:
            outline_file: Path to outline file
            project_name: Project name

        Returns:
            True if commit was created

        Example:
            hooks.commit_outline("outline.md", "resistance-novel")
        """
        message = f"docs(outline): Update outline for {project_name}"
        return self.commit(message, files=[outline_file])


def auto_commit(message: str, files: Optional[List[str]] = None,
               config: Optional[Dict] = None) -> bool:
    """
    Convenience function for simple auto-commits.

    Args:
        message: Commit message
        files: Optional list of files to stage
        config: Optional configuration

    Returns:
        True if commit was created

    Example:
        auto_commit("Update research notes", files=["notes.md"])
    """
    hooks = GitHooks(config)
    return hooks.commit(message, files)


def main():
    """CLI interface for git hooks."""
    import argparse
    import json

    parser = argparse.ArgumentParser(
        description='Git auto-commit hooks for Bookstrap',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Commit chapter
  python git_hooks.py --chapter chapter-03.md --title "The Revelation"

  # Commit entities
  python git_hooks.py --entities entities.json --source chapter-03.md

  # Commit research
  python git_hooks.py --research sources.md notes.md --topic "Lyon resistance"

  # Simple commit
  python git_hooks.py --message "Update outline" --files outline.md
        """
    )

    parser.add_argument(
        '--chapter',
        help='Chapter file to commit'
    )

    parser.add_argument(
        '--title',
        help='Chapter title'
    )

    parser.add_argument(
        '--chapter-num',
        type=int,
        help='Chapter number'
    )

    parser.add_argument(
        '--entities',
        help='Entities file to commit'
    )

    parser.add_argument(
        '--source',
        help='Source document for entities'
    )

    parser.add_argument(
        '--research',
        nargs='+',
        help='Research files to commit'
    )

    parser.add_argument(
        '--topic',
        help='Research topic'
    )

    parser.add_argument(
        '--message',
        help='Custom commit message'
    )

    parser.add_argument(
        '--files',
        nargs='+',
        help='Files to stage and commit'
    )

    parser.add_argument(
        '--config',
        help='Path to config file'
    )

    args = parser.parse_args()

    try:
        # Load config if provided
        config = None
        if args.config:
            with open(args.config, 'r') as f:
                config = json.load(f)

        # Initialize hooks
        hooks = GitHooks(config)

        # Execute appropriate commit type
        committed = False

        if args.chapter and args.title:
            committed = hooks.commit_chapter(args.chapter, args.title, args.chapter_num)
            action = "chapter"

        elif args.entities and args.source:
            committed = hooks.commit_entities(args.entities, args.source)
            action = "entities"

        elif args.research and args.topic:
            committed = hooks.commit_research(args.research, args.topic)
            action = "research"

        elif args.message and args.files:
            committed = hooks.commit(args.message, args.files)
            action = "files"

        else:
            parser.print_help()
            return 1

        if committed:
            print(f"Successfully committed {action}", file=sys.stderr)
            return 0
        else:
            print(f"No changes to commit for {action}", file=sys.stderr)
            return 0

    except GitHooksError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
