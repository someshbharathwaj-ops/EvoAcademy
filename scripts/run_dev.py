"""Development server runner script (Placeholder).

Future Responsibility:
    Launches local development server with hot reloading, interactive console,
    or local API endpoint for testing mentor queries.

Usage:
    python scripts/run_dev.py
"""

from pathlib import Path
import sys

# Ensure backend directory is in sys.path for direct script invocation
REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"

for p in [str(BACKEND_DIR), str(REPO_ROOT)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from app.main import main as app_main


def main() -> int:
    print("Starting Evolutionary Algorithm Mentor Surrogate in development mode...")
    return app_main()


if __name__ == "__main__":
    sys.exit(main())
