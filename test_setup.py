#!/usr/bin/env python3
"""
Quick test script to verify the setup is working correctly.

Usage:
    python test_setup.py
"""

import sys
from pathlib import Path


def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    try:
        import fastapi
        print("  ✓ FastAPI")
    except ImportError:
        print("  ✗ FastAPI (run: pip install fastapi)")
        return False

    try:
        import uvicorn
        print("  ✓ Uvicorn")
    except ImportError:
        print("  ✗ Uvicorn (run: pip install uvicorn)")
        return False

    try:
        import pydantic
        print("  ✓ Pydantic")
    except ImportError:
        print("  ✗ Pydantic (run: pip install pydantic)")
        return False

    return True


def test_structure():
    """Test that the project structure is correct."""
    print("\nTesting project structure...")

    required_dirs = [
        "backend",
        "backend/routers",
        "backend/services",
        "backend/models",
        "loader",
        "frontend",
        "data/raw_nodes",
        "data/compiled"
    ]

    required_files = [
        "backend/main.py",
        "backend/routers/nodes.py",
        "backend/services/node_service.py",
        "backend/models/schemas.py",
        "loader/parse.py",
        "loader/normalize.py",
        "frontend/index.html",
        "frontend/styles.css",
        "frontend/script.js",
        "requirements.txt",
        "README.md"
    ]

    all_ok = True

    for dir_path in required_dirs:
        if Path(dir_path).is_dir():
            print(f"  ✓ {dir_path}/")
        else:
            print(f"  ✗ {dir_path}/ (missing)")
            all_ok = False

    for file_path in required_files:
        if Path(file_path).is_file():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} (missing)")
            all_ok = False

    return all_ok


def test_data():
    """Test for data files."""
    print("\nChecking for data files...")

    raw_dir = Path("data/raw_nodes")
    json_files = list(raw_dir.glob("*.json"))

    if not json_files:
        print("  ⚠️  No JSON files found in data/raw_nodes/")
        print("     This is OK for testing, but you'll need to add HRC exports")
        print("     to see actual solver data.")
        return True

    print(f"  ✓ Found {len(json_files)} JSON file(s):")
    for f in json_files[:5]:  # Show first 5
        print(f"    - {f.name}")
    if len(json_files) > 5:
        print(f"    ... and {len(json_files) - 5} more")

    return True


def test_loader():
    """Test the loader module."""
    print("\nTesting loader module...")

    try:
        # Add project root to path
        project_root = Path(__file__).parent
        sys.path.insert(0, str(project_root))

        from loader import load_raw_nodes, normalize_nodes
        print("  ✓ Loader imports successful")

        # Try loading
        raw_nodes = load_raw_nodes("data/raw_nodes")
        print(f"  ✓ Loaded {len(raw_nodes)} raw node(s)")

        if raw_nodes:
            normalized = normalize_nodes(raw_nodes)
            print(f"  ✓ Normalized {len(normalized)} node(s)")

        return True
    except Exception as e:
        print(f"  ✗ Loader test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Preflop Solver Viewer - Setup Test")
    print("=" * 60)
    print()

    results = {
        "Imports": test_imports(),
        "Structure": test_structure(),
        "Data": test_data(),
        "Loader": test_loader()
    }

    print()
    print("=" * 60)
    print("Test Results:")
    print("=" * 60)

    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {test_name}")
        if not passed:
            all_passed = False

    print()

    if all_passed:
        print("🎉 All tests passed! Your setup looks good.")
        print()
        print("Next steps:")
        print("  1. Add your HRC JSON files to data/raw_nodes/")
        print("  2. Run: cd backend && python main.py")
        print("  3. Open: http://localhost:8000")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print()
        print("Common fixes:")
        print("  - Run: pip install -r requirements.txt")
        print("  - Verify all files were created correctly")

    print()


if __name__ == "__main__":
    main()
