"""Integration test against the real session store (skipped if not available)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from workflow_extractor.cli import run_pipeline

REAL_DB = os.path.expanduser("~/.copilot/session-store.db")


@pytest.mark.skipif(
    not os.path.exists(REAL_DB),
    reason="Real session store not available",
)
class TestRealSessionStore:
    def _make_args(self, **kwargs):
        class Args:
            db = REAL_DB
            since = None
            project = None
            min_cluster = 3
        for k, v in kwargs.items():
            setattr(Args, k, v)
        return Args()

    def test_extraction_completes(self):
        result = run_pipeline(self._make_args())
        assert result["total_sessions_analyzed"] > 0

    def test_clusters_found(self):
        result = run_pipeline(self._make_args())
        assert len(result["clusters"]) >= 1

    def test_cluster_has_user_messages(self):
        result = run_pipeline(self._make_args())
        if result["clusters"]:
            cluster = result["clusters"][0]
            assert len(cluster["user_messages"]) >= 3
            first_session = list(cluster["user_messages"].values())[0]
            assert len(first_session["messages"]) >= 1

    def test_with_min_cluster_1(self):
        result = run_pipeline(self._make_args(min_cluster=1))
        # Should find more clusters with lower threshold
        assert len(result["clusters"]) >= 2
