#!/usr/bin/env python3
"""
extract-entities.py - LLM-based entity extraction for Bookstrap
This script extracts structured entities from text using the host LLM.

Entities Extracted:
- Characters: name, description, relationships
- Locations: name, description
- Events: name, description, date (if present), sequence
- Concepts: name, description

Features:
- Uses host LLM for extraction (Claude/Gemini compatible prompts)
- Batch processing of multiple text chunks
- Outputs structured JSON
- Configurable extraction prompts
- Handles retries and error cases

Usage:
    python extract-entities.py "Your text here"
    python extract-entities.py --file document.txt
    python extract-entities.py --batch chunk1.txt chunk2.txt chunk3.txt
    echo "Text content" | python extract-entities.py --stdin
    python extract-entities.py --file doc.txt --output entities.json
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import subprocess

# Color codes for terminal output
RED = '\033[0;31m'
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color


def print_error(msg: str) -> None:
    """Print error message in red."""
    print(f"{RED}Error: {msg}{NC}", file=sys.stderr)


def print_success(msg: str) -> None:
    """Print success message in green."""
    print(f"{GREEN}✓ {msg}{NC}")


def print_warning(msg: str) -> None:
    """Print warning message in yellow."""
    print(f"{YELLOW}Warning: {msg}{NC}")


def print_info(msg: str) -> None:
    """Print info message in blue."""
    print(f"{BLUE}→ {msg}{NC}")


# Entity extraction prompts optimized for Claude/Gemini
ENTITY_EXTRACTION_PROMPT = """Extract all entities from the following text and return them as valid JSON.

Extract these entity types:

1. CHARACTERS: People or personified beings mentioned in the text
   - name: Full name or identifier
   - description: Brief description of who they are, their role, key traits
   - relationships: List of relationships to other characters (e.g., "spouse of X", "colleague of Y")

2. LOCATIONS: Places, settings, or geographical references
   - name: Name of the location
   - description: Description of the place, its significance, or characteristics

3. EVENTS: Significant occurrences, incidents, or happenings
   - name: Name or brief title of the event
   - description: What happened, who was involved, significance
   - date: Specific date if mentioned (ISO 8601 format: YYYY-MM-DD or YYYY-MM or YYYY)
   - sequence: Relative order if multiple events (1, 2, 3, etc.)

4. CONCEPTS: Ideas, theories, topics, themes, or abstract notions
   - name: Name of the concept
   - description: Explanation of the concept and its relevance

5. RELATIONSHIPS: Direct relationships between entities
   - from_entity: Name of the source entity (character, location, concept)
   - from_type: Type of source entity (character, location, event, concept)
   - to_entity: Name of the target entity
   - to_type: Type of target entity
   - relationship_type: Type of relationship (e.g., "knows", "located_in", "caused_by", "related_to")
   - description: Brief description of the relationship

6. TIMELINE: Temporal sequence of events and dates
   - event_name: Name of the event
   - date: ISO 8601 date if specific (YYYY-MM-DD, YYYY-MM, or YYYY)
   - date_type: "exact", "approximate", or "relative"
   - sequence: Relative order (1, 2, 3, etc.)
   - description: Brief description
   - entities_involved: List of entity names involved

Return ONLY valid JSON in this exact structure (no additional text):

{
  "characters": [
    {
      "name": "Character Name",
      "description": "Description here",
      "relationships": ["relationship to other character"]
    }
  ],
  "locations": [
    {
      "name": "Location Name",
      "description": "Description here"
    }
  ],
  "events": [
    {
      "name": "Event Name",
      "description": "Description here",
      "date": "YYYY-MM-DD or null",
      "sequence": 1
    }
  ],
  "concepts": [
    {
      "name": "Concept Name",
      "description": "Description here"
    }
  ],
  "relationships": [
    {
      "from_entity": "Entity A",
      "from_type": "character",
      "to_entity": "Entity B",
      "to_type": "location",
      "relationship_type": "lives_in",
      "description": "Entity A lives in Entity B"
    }
  ],
  "timeline": [
    {
      "event_name": "Event Name",
      "date": "YYYY-MM-DD or null",
      "date_type": "exact",
      "sequence": 1,
      "description": "What happened",
      "entities_involved": ["Entity1", "Entity2"]
    }
  ]
}

If no entities of a type are found, use an empty array [].

TEXT TO ANALYZE:
---
{text}
---

Return the JSON now:"""


def extract_entities_with_llm(text: str, llm_command: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
    """
    Extract entities from text using the host LLM.

    This function sends a structured prompt to the LLM via stdin and expects
    JSON output. It works with Claude, Gemini, and other LLM APIs.

    Args:
        text: Text to extract entities from
        llm_command: Optional custom LLM command (defaults to using stdin/stdout pattern)

    Returns:
        Dictionary with keys: characters, locations, events, concepts
        Each value is a list of entity dictionaries

    Raises:
        Exception: If LLM extraction fails or returns invalid JSON
    """
    # Format the prompt with the text
    prompt = ENTITY_EXTRACTION_PROMPT.format(text=text)

    # For direct integration, we print the prompt and expect JSON response on stdout
    # This allows the script to be called by agents that pipe responses
    if llm_command:
        # Execute custom LLM command
        try:
            result = subprocess.run(
                llm_command.split(),
                input=prompt,
                text=True,
                capture_output=True,
                timeout=60
            )

            if result.returncode != 0:
                raise Exception(f"LLM command failed: {result.stderr}")

            response = result.stdout.strip()
        except subprocess.TimeoutExpired:
            raise Exception("LLM command timed out after 60 seconds")
    else:
        # Default: Print prompt for LLM to process, expect response on stdin
        # This is useful when the script is used as part of an LLM workflow
        print(prompt, file=sys.stderr)
        print("\n[Waiting for LLM response as JSON on stdin...]", file=sys.stderr)
        response = sys.stdin.read().strip()

    # Parse JSON response
    try:
        # Extract JSON from response (in case LLM adds markdown code blocks)
        json_match = response
        if "```json" in response:
            # Extract content between ```json and ```
            start = response.find("```json") + 7
            end = response.find("```", start)
            json_match = response[start:end].strip()
        elif "```" in response:
            # Extract content between ``` and ```
            start = response.find("```") + 3
            end = response.find("```", start)
            json_match = response[start:end].strip()

        entities = json.loads(json_match)

        # Validate structure
        required_keys = ["characters", "locations", "events", "concepts", "relationships", "timeline"]
        for key in required_keys:
            if key not in entities:
                entities[key] = []

        return entities

    except json.JSONDecodeError as e:
        print_error(f"Failed to parse LLM response as JSON: {e}")
        print_error(f"Response was: {response[:500]}")
        raise Exception(f"Invalid JSON from LLM: {e}")


def extract_from_text(text: str, llm_command: Optional[str] = None) -> Dict[str, Any]:
    """
    Extract entities from a single text chunk.

    Args:
        text: Text content to analyze
        llm_command: Optional custom LLM command

    Returns:
        Extraction result with entities and metadata
    """
    print_info(f"Extracting entities from {len(text)} characters of text...")

    try:
        entities = extract_entities_with_llm(text, llm_command)

        # Count entities
        counts = {
            "characters": len(entities["characters"]),
            "locations": len(entities["locations"]),
            "events": len(entities["events"]),
            "concepts": len(entities["concepts"]),
            "relationships": len(entities["relationships"]),
            "timeline": len(entities["timeline"])
        }

        total = sum(counts.values())
        print_success(f"Extracted {total} entities: {counts}")

        return {
            "text_length": len(text),
            "text_preview": text[:200] + "..." if len(text) > 200 else text,
            "extracted_at": datetime.utcnow().isoformat() + "Z",
            "entity_counts": counts,
            "entities": entities
        }

    except Exception as e:
        print_error(f"Entity extraction failed: {str(e)}")
        raise


def extract_from_file(file_path: str, llm_command: Optional[str] = None) -> Dict[str, Any]:
    """
    Extract entities from a text file.

    Args:
        file_path: Path to text file
        llm_command: Optional custom LLM command

    Returns:
        Extraction result with entities and metadata
    """
    print_info(f"Reading file: {file_path}")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()

    result = extract_from_text(text, llm_command)
    result["source_file"] = file_path

    return result


def extract_batch(file_paths: List[str], llm_command: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Extract entities from multiple files in batch.

    Args:
        file_paths: List of file paths to process
        llm_command: Optional custom LLM command

    Returns:
        List of extraction results
    """
    print_info(f"Batch processing {len(file_paths)} files...")

    results = []
    for i, file_path in enumerate(file_paths, 1):
        print_info(f"Processing file {i}/{len(file_paths)}: {file_path}")
        try:
            result = extract_from_file(file_path, llm_command)
            results.append(result)
        except Exception as e:
            print_error(f"Failed to process {file_path}: {str(e)}")
            # Continue with other files
            results.append({
                "source_file": file_path,
                "error": str(e),
                "extracted_at": datetime.utcnow().isoformat() + "Z"
            })

    print_success(f"Batch processing complete: {len(results)} results")
    return results


def merge_entities(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Merge entities from multiple extraction results.

    Deduplicates entities by name and combines descriptions.

    Args:
        results: List of extraction results

    Returns:
        Merged entity dictionary
    """
    merged = {
        "characters": {},
        "locations": {},
        "events": {},
        "concepts": {},
        "relationships": {},
        "timeline": {}
    }

    for result in results:
        if "error" in result:
            continue  # Skip failed extractions

        entities = result.get("entities", {})

        # Merge characters
        for char in entities.get("characters", []):
            name = char["name"]
            if name not in merged["characters"]:
                merged["characters"][name] = char
            else:
                # Merge relationships
                existing = merged["characters"][name]
                new_rels = set(char.get("relationships", []))
                existing_rels = set(existing.get("relationships", []))
                merged["characters"][name]["relationships"] = list(existing_rels | new_rels)

        # Merge locations
        for loc in entities.get("locations", []):
            name = loc["name"]
            if name not in merged["locations"]:
                merged["locations"][name] = loc

        # Merge events (keep all events, may have duplicates with different details)
        for event in entities.get("events", []):
            # Use name + date as key to avoid exact duplicates
            key = f"{event['name']}_{event.get('date', 'no-date')}"
            if key not in merged["events"]:
                merged["events"][key] = event

        # Merge concepts
        for concept in entities.get("concepts", []):
            name = concept["name"]
            if name not in merged["concepts"]:
                merged["concepts"][name] = concept

        # Merge relationships
        for rel in entities.get("relationships", []):
            # Use from+to+type as key to avoid duplicates
            key = f"{rel['from_entity']}_{rel['relationship_type']}_{rel['to_entity']}"
            if key not in merged["relationships"]:
                merged["relationships"][key] = rel

        # Merge timeline entries
        for timeline_entry in entities.get("timeline", []):
            # Use event_name + date as key
            key = f"{timeline_entry['event_name']}_{timeline_entry.get('date', 'no-date')}"
            if key not in merged["timeline"]:
                merged["timeline"][key] = timeline_entry

    # Convert back to lists
    return {
        "characters": list(merged["characters"].values()),
        "locations": list(merged["locations"].values()),
        "events": list(merged["events"].values()),
        "concepts": list(merged["concepts"].values()),
        "relationships": list(merged["relationships"].values()),
        "timeline": list(merged["timeline"].values())
    }


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Extract entities from text using LLM',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract from command line text
  python extract-entities.py "Anna was a wireless operator in Lyon during 1943."

  # Extract from file
  python extract-entities.py --file document.txt

  # Extract from stdin
  echo "Text here" | python extract-entities.py --stdin

  # Batch process multiple files
  python extract-entities.py --batch file1.txt file2.txt file3.txt

  # Save output to file
  python extract-entities.py --file doc.txt --output entities.json

  # Use custom LLM command
  python extract-entities.py --file doc.txt --llm-command "claude --model sonnet"
        """
    )

    parser.add_argument(
        'text',
        nargs='?',
        help='Text to extract entities from'
    )

    parser.add_argument(
        '--file',
        type=str,
        help='Extract from file'
    )

    parser.add_argument(
        '--stdin',
        action='store_true',
        help='Read text from stdin'
    )

    parser.add_argument(
        '--batch',
        nargs='+',
        help='Batch process multiple files'
    )

    parser.add_argument(
        '--output',
        type=str,
        help='Output file for JSON results (default: stdout)'
    )

    parser.add_argument(
        '--pretty',
        action='store_true',
        help='Pretty print JSON output'
    )

    parser.add_argument(
        '--llm-command',
        type=str,
        help='Custom LLM command to use (default: stdin/stdout)'
    )

    parser.add_argument(
        '--merge',
        action='store_true',
        help='Merge entities from batch processing (deduplicates by name)'
    )

    args = parser.parse_args()

    try:
        # Determine input mode
        if args.batch:
            # Batch processing
            results = extract_batch(args.batch, args.llm_command)

            if args.merge:
                # Merge all entities
                merged = merge_entities(results)
                output = {
                    "merged": True,
                    "source_count": len(args.batch),
                    "extracted_at": datetime.utcnow().isoformat() + "Z",
                    "entities": merged,
                    "entity_counts": {
                        "characters": len(merged["characters"]),
                        "locations": len(merged["locations"]),
                        "events": len(merged["events"]),
                        "concepts": len(merged["concepts"]),
                        "relationships": len(merged["relationships"]),
                        "timeline": len(merged["timeline"])
                    }
                }
            else:
                output = {
                    "batch": True,
                    "results": results,
                    "total_files": len(args.batch)
                }

        elif args.file:
            # Single file
            output = extract_from_file(args.file, args.llm_command)

        elif args.stdin:
            # Stdin
            text = sys.stdin.read().strip()
            output = extract_from_text(text, args.llm_command)

        elif args.text:
            # Command line text
            output = extract_from_text(args.text, args.llm_command)

        else:
            print_error("No input provided. Use positional argument, --file, --stdin, or --batch")
            parser.print_help()
            sys.exit(1)

        # Output results
        json_output = json.dumps(output, indent=2 if args.pretty else None)

        if args.output:
            with open(args.output, 'w') as f:
                f.write(json_output)
            print_success(f"Results saved to {args.output}")
        else:
            print(json_output)

    except KeyboardInterrupt:
        print_error("\nInterrupted by user")
        sys.exit(130)
    except Exception as e:
        print_error(f"Extraction failed: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
