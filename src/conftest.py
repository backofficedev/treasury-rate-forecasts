import pytest
from chartbook.env import get_project_root


def pytest_sessionstart(session):
    """The tests read what the build wrote, so stop with one message if there is no build."""
    if not (get_project_root() / "_output" / "rate_forecast_metrics.json").exists():
        pytest.exit("Nothing is built yet. Run `uv run chartbook run` first.", returncode=1)
