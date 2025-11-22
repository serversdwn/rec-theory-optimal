"""
Service layer for node data operations.
"""

from typing import Dict, List, Optional, Any
import json
from pathlib import Path


class NodeService:
    """
    Service for accessing and filtering solver node data.
    """

    def __init__(self):
        self.nodes_db: Dict[str, Dict[str, Any]] = {}
        self._loaded = False

    def load_nodes(self, db_path: str = "data/compiled/nodes.json"):
        """
        Load normalized nodes from compiled database.

        Args:
            db_path: Path to compiled nodes JSON file
        """
        db_file = Path(db_path)

        if not db_file.exists():
            print(f"Warning: {db_path} does not exist. Node database is empty.")
            print("Run the loader to generate compiled nodes first.")
            self.nodes_db = {}
            self._loaded = False
            return

        try:
            with open(db_file, 'r', encoding='utf-8') as f:
                self.nodes_db = json.load(f)
            self._loaded = True
            print(f"Loaded {len(self.nodes_db)} nodes from {db_path}")
        except Exception as e:
            print(f"Error loading nodes database: {e}")
            self.nodes_db = {}
            self._loaded = False

    def get_all_node_ids(self) -> List[str]:
        """
        Get list of all node IDs.

        Returns:
            List of node ID strings
        """
        return list(self.nodes_db.keys())

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """
        Get complete node information by ID.

        Args:
            node_id: Node identifier

        Returns:
            Node data dictionary or None if not found
        """
        return self.nodes_db.get(node_id)

    def get_node_range(self, node_id: str) -> Optional[Dict[str, Any]]:
        """
        Get only the ranges for a specific node.

        Args:
            node_id: Node identifier

        Returns:
            Ranges dictionary or None if node not found
        """
        node = self.get_node(node_id)
        if not node:
            return None
        return node.get('ranges', {})

    def get_filtered_range(self, node_id: str, action: str) -> Optional[Dict[str, float]]:
        """
        Get hands that take a specific action.

        Args:
            node_id: Node identifier
            action: Action to filter by (fold/call/raise)

        Returns:
            Dictionary of hand -> frequency for hands with non-zero frequency
        """
        ranges = self.get_node_range(node_id)
        if not ranges:
            return None

        filtered = {}
        for hand, strategy in ranges.items():
            # Get frequency for the specified action
            freq = strategy.get(action, 0.0)
            if freq > 0.0:
                filtered[hand] = freq

        return filtered

    def get_node_summary(self, node_id: str) -> Optional[Dict[str, Any]]:
        """
        Get summary information about a node (without full ranges).

        Args:
            node_id: Node identifier

        Returns:
            Summary dictionary with player, sequence, and actions
        """
        node = self.get_node(node_id)
        if not node:
            return None

        return {
            'node_id': node_id,
            'player': node.get('player'),
            'sequence': node.get('sequence', []),
            'actions': node.get('actions', []),
            'hand_count': len(node.get('ranges', {}))
        }

    def is_loaded(self) -> bool:
        """Check if node database has been loaded."""
        return self._loaded


# Global instance
node_service = NodeService()
