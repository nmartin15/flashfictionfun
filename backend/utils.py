"""Backend utility functions."""
import sys
from pathlib import Path


def add_project_root_to_path() -> None:
    """
    Ensure project root is on sys.path when not installed editable.

    Prefer `pip install -e .` from the repo root so this is a no-op.
    """
    try:
        import src  # noqa: F401
        return
    except ImportError:
        pass

    project_root = Path(__file__).resolve().parent.parent
    root_str = str(project_root)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)
