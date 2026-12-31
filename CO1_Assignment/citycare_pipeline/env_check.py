"""Task 2: Verify Python version and required standard-library modules."""

import sys


def main() -> None:
    print(f"Python version: {sys.version.split()[0]}")
    modules = ["csv", "json", "xml.etree.ElementTree", "sqlite3", "datetime", "re", "logging", "unittest"]
    for mod in modules:
        __import__(mod)
        print(f"  [OK] {mod}")


if __name__ == "__main__":
    main()
