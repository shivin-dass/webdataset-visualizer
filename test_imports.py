#!/usr/bin/env python3
"""Test script to verify all dependencies are installed correctly."""

import sys

def test_imports():
    """Test that all required modules can be imported."""
    modules = [
        ("gradio", "gradio"),
        ("webdataset", "webdataset"),
        ("matplotlib", "matplotlib.pyplot"),
        ("numpy", "numpy"),
        ("PIL", "PIL.Image"),
        ("fsspec", "fsspec"),
        ("s3fs", "s3fs"),
    ]

    print("Testing module imports...\n")

    failed = []
    for display_name, module_path in modules:
        try:
            __import__(module_path)
            print(f"✓ {display_name}")
        except ImportError as e:
            print(f"✗ {display_name}: {e}")
            failed.append(display_name)

    print()

    if failed:
        print(f"❌ Failed to import: {', '.join(failed)}")
        print("\nTo fix, run:")
        print("  pip install -r requirements.txt")
        return False
    else:
        print("✅ All dependencies imported successfully!")
        print("\nYou can now run the visualizer:")
        print("  python app.py")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
