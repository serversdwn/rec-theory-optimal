"""
Parse raw HRC JSON export files.

Each JSON file represents a decision node in the preflop game tree.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any


def load_raw_nodes(data_dir: str = "data/raw_nodes") -> List[Dict[str, Any]]:
    """
    Load all JSON files from the specified directory.

    Args:
        data_dir: Path to directory containing raw HRC JSON exports

    Returns:
        List of raw node dictionaries
    """
    nodes = []
    data_path = Path(data_dir)

    if not data_path.exists():
        print(f"Warning: {data_dir} does not exist. Creating it...")
        data_path.mkdir(parents=True, exist_ok=True)
        return nodes

    # Load all JSON files
    json_files = sorted(data_path.glob("*.json"))

    if not json_files:
        print(f"Warning: No JSON files found in {data_dir}")
        return nodes

    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                node_data = json.load(f)
                # Store the filename as metadata
                node_data['_source_file'] = json_file.name
                nodes.append(node_data)
                print(f"Loaded: {json_file.name}")
        except json.JSONDecodeError as e:
            print(f"Error parsing {json_file.name}: {e}")
        except Exception as e:
            print(f"Error loading {json_file.name}: {e}")

    print(f"\nTotal nodes loaded: {len(nodes)}")
    return nodes


def get_node_metadata(node: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract basic metadata from a raw node.

    Args:
        node: Raw node dictionary

    Returns:
        Dictionary containing node metadata
    """
    return {
        'player': node.get('player'),
        'street': node.get('street', 0),
        'sequence': node.get('sequence', []),
        'actions': node.get('actions', []),
        'source_file': node.get('_source_file', 'unknown')
    }
