#!/usr/bin/env python3
"""
hook_runner.py - Hook configuration for task lifecycle events

Provides hook system for Bookstrap workflow events:
- pre-write hooks (run before writing)
- post-write hooks (run after writing)
- pre-research hooks
- post-research hooks
- pre-edit hooks
- post-edit hooks

Usage:
    from hook_runner import HookRunner, register_hook, run_hooks

    # Initialize runner
    hooks = HookRunner(config)

    # Register hooks
    hooks.register('post-write', 'extract-entities',
                  'python scripts/extract-entities.py {file}')
    hooks.register('post-write', 'git-commit',
                  'python scripts/git_hooks.py --chapter {file} --title {title}')

    # Run hooks
    hooks.run('post-write', context={'file': 'chapter-03.md', 'title': 'Chapter 3'})
"""

import subprocess
import sys
import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass


class HookError(Exception):
    """Raised when hook execution fails."""
    pass


@dataclass
class Hook:
    """Hook definition."""
    name: str
    command: str
    enabled: bool = True
    on_failure: str = 'warn'  # 'ignore', 'warn', or 'fail'


class HookRunner:
    """
    Hook runner for Bookstrap workflow events.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize hook runner.

        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self.hooks: Dict[str, List[Hook]] = {}

        # Load hooks from config
        self._load_from_config()

    def _load_from_config(self):
        """Load hooks from configuration."""
        if not self.config:
            return

        hooks_config = self.config.get('hooks', {})

        for event, hook_list in hooks_config.items():
            if not isinstance(hook_list, list):
                continue

            for hook_def in hook_list:
                if isinstance(hook_def, dict):
                    self.register(
                        event,
                        hook_def.get('name', 'unnamed'),
                        hook_def.get('command', ''),
                        enabled=hook_def.get('enabled', True),
                        on_failure=hook_def.get('on_failure', 'warn')
                    )

    def register(self, event: str, name: str, command: str,
                enabled: bool = True, on_failure: str = 'warn'):
        """
        Register a hook for an event.

        Args:
            event: Event name (e.g., 'post-write', 'pre-research')
            name: Hook name
            command: Command to execute (supports {variable} substitution)
            enabled: Whether hook is enabled
            on_failure: Failure handling ('ignore', 'warn', 'fail')

        Example:
            hooks.register('post-write', 'extract-entities',
                          'python extract-entities.py {file}')
        """
        if event not in self.hooks:
            self.hooks[event] = []

        hook = Hook(
            name=name,
            command=command,
            enabled=enabled,
            on_failure=on_failure
        )

        self.hooks[event].append(hook)

    def run(self, event: str, context: Optional[Dict[str, Any]] = None,
           verbose: bool = False) -> Dict[str, Any]:
        """
        Run all hooks for an event.

        Args:
            event: Event name
            context: Context variables for command substitution
            verbose: Whether to print verbose output

        Returns:
            Dictionary with execution results

        Example:
            results = hooks.run('post-write', {
                'file': 'chapter-03.md',
                'title': 'Chapter 3',
                'chapter_num': 3
            })
        """
        if event not in self.hooks:
            return {'event': event, 'hooks_run': 0, 'errors': []}

        context = context or {}
        results = {
            'event': event,
            'hooks_run': 0,
            'successful': 0,
            'failed': 0,
            'errors': []
        }

        for hook in self.hooks[event]:
            if not hook.enabled:
                continue

            if verbose:
                print(f"Running hook: {hook.name}", file=sys.stderr)

            try:
                self._run_hook(hook, context, verbose)
                results['successful'] += 1

            except HookError as e:
                results['failed'] += 1
                results['errors'].append({
                    'hook': hook.name,
                    'error': str(e)
                })

                if hook.on_failure == 'fail':
                    raise
                elif hook.on_failure == 'warn':
                    print(f"Warning: Hook '{hook.name}' failed: {e}", file=sys.stderr)
                # 'ignore' - continue silently

            results['hooks_run'] += 1

        return results

    def _run_hook(self, hook: Hook, context: Dict[str, Any], verbose: bool):
        """
        Run a single hook.

        Args:
            hook: Hook to run
            context: Context variables
            verbose: Whether to print verbose output

        Raises:
            HookError: If hook execution fails
        """
        # Substitute variables in command
        command = hook.command
        for key, value in context.items():
            placeholder = '{' + key + '}'
            command = command.replace(placeholder, str(value))

        # Check for unsubstituted variables
        if '{' in command and '}' in command:
            if verbose:
                print(f"Warning: Command has unsubstituted variables: {command}", file=sys.stderr)

        # Execute command
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            if verbose and result.stdout:
                print(result.stdout)

            if result.returncode != 0:
                raise HookError(f"Command failed with code {result.returncode}: {result.stderr}")

        except subprocess.TimeoutExpired:
            raise HookError("Command timed out after 5 minutes")
        except Exception as e:
            raise HookError(f"Command execution failed: {e}")

    def list_hooks(self, event: Optional[str] = None) -> Dict[str, List[Dict]]:
        """
        List registered hooks.

        Args:
            event: Optional event to filter by

        Returns:
            Dictionary of hooks by event

        Example:
            all_hooks = hooks.list_hooks()
            write_hooks = hooks.list_hooks('post-write')
        """
        if event:
            return {
                event: [
                    {'name': h.name, 'command': h.command, 'enabled': h.enabled}
                    for h in self.hooks.get(event, [])
                ]
            }
        else:
            return {
                evt: [
                    {'name': h.name, 'command': h.command, 'enabled': h.enabled}
                    for h in hook_list
                ]
                for evt, hook_list in self.hooks.items()
            }


def run_hooks(event: str, context: Optional[Dict] = None,
             config: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Convenience function to run hooks.

    Args:
        event: Event name
        context: Context variables
        config: Optional configuration

    Returns:
        Execution results

    Example:
        run_hooks('post-write', {'file': 'chapter-03.md', 'title': 'Chapter 3'})
    """
    runner = HookRunner(config)
    return runner.run(event, context)


def main():
    """CLI interface for hook runner."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Hook runner for Bookstrap workflow events',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run post-write hooks
  python hook_runner.py --event post-write --context '{"file": "chapter-03.md"}'

  # List all hooks
  python hook_runner.py --list

  # List hooks for specific event
  python hook_runner.py --list --event post-write

  # Run hook with config file
  python hook_runner.py --event post-research --config bookstrap.config.json
        """
    )

    parser.add_argument(
        '--event',
        help='Event name to run hooks for'
    )

    parser.add_argument(
        '--context',
        help='JSON context for variable substitution'
    )

    parser.add_argument(
        '--config',
        help='Path to config file'
    )

    parser.add_argument(
        '--list',
        action='store_true',
        help='List registered hooks'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Verbose output'
    )

    args = parser.parse_args()

    try:
        # Load config
        config = None
        if args.config:
            with open(args.config, 'r') as f:
                config = json.load(f)

        # Initialize runner
        runner = HookRunner(config)

        if args.list:
            # List hooks
            hooks = runner.list_hooks(args.event)
            print(json.dumps(hooks, indent=2))
            return 0

        elif args.event:
            # Run hooks
            context = {}
            if args.context:
                context = json.loads(args.context)

            results = runner.run(args.event, context, verbose=args.verbose)

            print(json.dumps(results, indent=2))

            # Exit with error if hooks failed
            if results['failed'] > 0:
                return 1

            return 0

        else:
            parser.print_help()
            return 1

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
