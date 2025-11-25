"""
Normalize HRC JSON exports into a unified internal format.

Target format:
{
  "node_id": {
    "player": 4,
    "sequence": ["R1500", "F", "F"],
    "actions": [
      {"action": "F", "amount": 0},
      {"action": "C", "amount": 1400},
      {"action": "R", "amount": 4500}
    ],
    "ranges": {
      "A2s": {
        "fold": 0.20,
        "call": 0.80,
        "raise": 0.00,
        "best_action": "call",
        "evs": {
          "fold": 0.0,
          "call": -0.55,
          "raise": -5.31
        }
      }
    }
  }
}
"""

from typing import Dict, List, Any
import hashlib


def generate_node_id(sequence: List[str], player: int) -> str:
    """
    Generate a unique node ID based on action sequence and player.

    Args:
        sequence: List of actions leading to this node
        player: Acting player number

    Returns:
        Unique node identifier
    """
    # Use sequence + player to create deterministic ID
    seq_str = "-".join(sequence) if sequence else "root"
    node_str = f"{seq_str}_p{player}"
    # Use first 12 chars of hash for readability
    return hashlib.md5(node_str.encode()).hexdigest()[:12]


def map_action_type(action_type: str) -> str:
    """
    Map HRC action types to normalized format.

    Args:
        action_type: HRC action type (F, C, R, etc.)

    Returns:
        Normalized action name
    """
    mapping = {
        'F': 'fold',
        'C': 'call',
        'R': 'raise',
        'A': 'allin',  # All-in might be represented differently
    }
    return mapping.get(action_type, action_type.lower())


def normalize_actions(raw_actions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Normalize action list from HRC format.

    Args:
        raw_actions: List of action dicts with 'type' and 'amount'

    Returns:
        List of normalized action dicts
    """
    normalized = []
    for action in raw_actions:
        normalized.append({
            'action': map_action_type(action.get('type', '')),
            'amount': action.get('amount', 0)
        })
    return normalized


def normalize_hand_strategy(
    hand: str,
    hand_data: Dict[str, Any],
    actions: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Normalize a single hand's strategy.

    Args:
        hand: Hand notation (e.g., "AKs", "22")
        hand_data: Raw hand data with 'played' and 'evs'
        actions: List of available actions

    Returns:
        Normalized hand strategy
    """
    played = hand_data.get('played', [])
    evs = hand_data.get('evs', [])

    # Build frequency and EV maps
    strategy = {}
    ev_map = {}

    for i, action in enumerate(actions):
        action_name = action['action']
        freq = played[i] if i < len(played) else 0.0
        ev = evs[i] if i < len(evs) else 0.0

        strategy[action_name] = round(freq, 3)
        ev_map[action_name] = round(ev, 2)

    # Determine best action (highest EV)
    best_action = max(ev_map.items(), key=lambda x: x[1])[0] if ev_map else None

    return {
        **strategy,
        'best_action': best_action,
        'evs': ev_map
    }


def normalize_node(raw_node: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
    """
    Normalize a single raw node into the target format.

    Args:
        raw_node: Raw node data from HRC JSON

    Returns:
        Tuple of (node_id, normalized_node_data)
    """
    # Extract metadata
    player = raw_node.get('player')
    sequence = raw_node.get('sequence', [])
    raw_actions = raw_node.get('actions', [])
    hands_data = raw_node.get('hands', {})

    # Generate node ID
    node_id = generate_node_id(sequence, player)

    # Normalize actions
    actions = normalize_actions(raw_actions)

    # Normalize all hands
    ranges = {}
    for hand, hand_data in hands_data.items():
        ranges[hand] = normalize_hand_strategy(hand, hand_data, actions)

    # Build normalized node
    normalized = {
        'player': player,
        'sequence': sequence,
        'actions': actions,
        'ranges': ranges,
        '_source_file': raw_node.get('_source_file', 'unknown')
    }

    return node_id, normalized


def normalize_nodes(raw_nodes: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Normalize all raw nodes into the target format.

    Args:
        raw_nodes: List of raw node dictionaries

    Returns:
        Dictionary mapping node_id to normalized node data
    """
    normalized_db = {}

    for raw_node in raw_nodes:
        try:
            node_id, normalized_node = normalize_node(raw_node)
            normalized_db[node_id] = normalized_node
            print(f"Normalized node: {node_id} (player {normalized_node['player']}, "
                  f"{len(normalized_node['ranges'])} hands)")
        except Exception as e:
            source = raw_node.get('_source_file', 'unknown')
            print(f"Error normalizing node from {source}: {e}")

    print(f"\nTotal normalized nodes: {len(normalized_db)}")
    return normalized_db


def save_normalized_db(db: Dict[str, Dict[str, Any]], output_path: str = "data/compiled/nodes.json"):
    """
    Save normalized database to JSON file.

    Args:
        db: Normalized database
        output_path: Path to save compiled database
    """
    import json
    from pathlib import Path

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(db, f, indent=2)

    print(f"Saved normalized database to: {output_path}")
