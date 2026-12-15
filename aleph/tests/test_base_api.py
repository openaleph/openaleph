from unittest.mock import patch

from aleph.core import cache
from aleph.logic.collections import compute_collections
from aleph.model import Role
from aleph.tests.util import TestCase


class BaseApiTestCase(TestCase):
    def setUp(self):
        super(BaseApiTestCase, self).setUp()

    def test_404(self):
        res = self.client.get("/banana/split")
        assert res.status_code == 404, res
        assert "status" in res.json, res.json
        assert "message" in res.json, res.json

    def test_metadata(self):
        res = self.client.get("/api/2/metadata")
        assert res.status_code == 200, res
        assert "categories" in res.json, res.json
        categories = res.json["categories"]
        assert "leak" in categories, categories

    def test_statistics(self):
        cache.flush()

        res = self.client.get("/api/2/statistics")
        assert res.status_code == 200, res
        assert "things" not in res.json, res.json

        self.load_fixtures()
        compute_collections()
        res = self.client.get("/api/2/statistics")
        assert res.status_code == 200, res
        assert res.json["collections"] == 1, res.json
        assert res.json["things"] == 2, res.json

        _, headers = self.login(is_admin=True)
        res = self.client.get("/api/2/statistics", headers=headers)
        assert res.status_code == 200, res
        assert res.json["collections"] == 1, res.json
        assert res.json["things"] == 2, res.json

    def test_healthz(self) -> None:
        # must not touch any backing service
        error = RuntimeError("no database")
        with patch.object(Role, "load_id", side_effect=error):
            with patch("aleph.views.base_api._check_postgres", side_effect=error):
                for url in ("/healthz", "/healthz?full=0"):
                    res = self.client.get(url)
                    assert res.status_code == 200, res
                    assert res.json["status"] == "ok", res.json

        res = self.client.get("/api/2/healthz")
        assert res.status_code == 404, res

    def test_healthz_full(self) -> None:
        res = self.client.get("/healthz?full=1")
        assert res.status_code == 200, res
        assert res.json["status"] == "ok", res.json

    def test_healthz_full_failure(self) -> None:
        self.app.config["PROPAGATE_EXCEPTIONS"] = False
        with patch(
            "aleph.views.base_api._check_redis", side_effect=RuntimeError("down")
        ):
            res = self.client.get("/healthz?full=1")
        assert res.status_code == 500, res
        assert res.json["status"] == "error", res.json
