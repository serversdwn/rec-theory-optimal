#!/usr/bin/env python3
"""
Standalone script to load and normalize HRC solver data.

Usage:
    python run_loader.py

This will:
1. Load all JSON files from data/raw_nodes/
2. Normalize them into the internal format
3. Save to data/compiled/nodes.json
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from loader import load_raw_nodes, normalize_nodes
from loader.normalize import save_normalized_db


def main():
    """Main loader execution."""
    print("=" * 60)
    print("HRC Solver Data Loader")
    print("=" * 60)
    print()

    # Configuration
    raw_dir = "data/raw_nodes"
    output_file = "data/compiled/nodes.json"

    # Step 1: Load raw nodes
    print("📂 Loading raw JSON files...")
    raw_nodes = load_raw_nodes(raw_dir)

    if not raw_nodes:
        print("\n⚠️  No JSON files found!")
        print(f"   Please place your HRC exports in: {raw_dir}/")
        print()
        print("Example structure:")
        print("  data/raw_nodes/")
        print("    ├── 0.json")
        print("    ├── 1.json")
        print("    └── 2.json")
        return

    print()

    # Step 2: Normalize
    print("🔄 Normalizing nodes...")
    normalized_db = normalize_nodes(raw_nodes)

    print()

    # Step 3: Save
    print("💾 Saving compiled database...")
    save_normalized_db(normalized_db, output_file)

    print()
    print("=" * 60)
    print("✅ Loader completed successfully!")
    print("=" * 60)
    print()
    print(f"📊 Statistics:")
    print(f"   - Raw files processed: {len(raw_nodes)}")
    print(f"   - Nodes generated: {len(normalized_db)}")
    print(f"   - Output file: {output_file}")
    print()
    print("🚀 You can now start the backend server:")
    print("   cd backend")
    print("   python main.py")
    print()


if __name__ == "__main__":
    main()
