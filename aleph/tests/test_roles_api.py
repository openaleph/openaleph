import json

from aleph.core import db, mail
from aleph.logic.roles import create_group, user_add
from aleph.model import Role
from aleph.settings import SETTINGS
from aleph.tests.factories.models import RoleFactory
from aleph.tests.util import TestCase


class RolesApiTestCase(TestCase):
    def setUp(self):
        super(RolesApiTestCase, self).setUp()
        self.create_user(foreign_id="user_1")
        self.create_user(foreign_id="user_2")
        self.rolex = self.create_user(foreign_id="user_3")

    def test_suggest(self):
        res = self.client.get("/api/2/roles/_suggest")
        assert res.status_code == 403, res
        _, headers = self.login(is_admin=True)
        res = self.client.get("/api/2/roles/_suggest?prefix=user", headers=headers)
        assert res.status_code == 200, res
        assert res.json["total"] >= 3, res.json

    def test_suggest_disabled(self):
        _, headers = self.login(is_admin=True)
        SETTINGS.SHARE_SUGGEST_ROLES = False
        res = self.client.get("/api/2/roles/_suggest?prefix=user", headers=headers)
        assert res.status_code == 403, res
        SETTINGS.SHARE_SUGGEST_ROLES = True

    def test_view(self):
        res = self.client.get("/api/2/roles/%s" % self.rolex)
        assert res.status_code == 404, res
        role, headers = self.login()
        res = self.client.get("/api/2/roles/%s" % role.id, headers=headers)
        assert res.status_code == 200, res
        # assert res.json['total'] >= 6, res.json

    def test_update(self):
        res = self.client.post("/api/2/roles/%s" % self.rolex)
        assert res.status_code == 404, res
        role, headers = self.login()
        url = "/api/2/roles/%s" % role.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res.json
        data = res.json
        data["name"] = "John Doe"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type="application/json"
        )
        assert res.status_code == 200, res.json
        assert res.json["name"] == data["name"], res.json

        data["name"] = ""
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type="application/json"
        )
        assert res.status_code == 400, res

    def test_code_when_no_email(self):
        SETTINGS.PASSWORD_LOGIN = True
        with mail.record_messages() as outbox:
            res = self.client.post("/api/2/roles/code")
            assert res.status_code == 400, res
            assert len(outbox) == 0, outbox

    def test_code_has_email(self):
        SETTINGS.PASSWORD_LOGIN = True
        email = self.fake.email()
        with mail.record_messages() as outbox:
            res = self.client.post("/api/2/roles/code", data=dict(email=email))
            assert res.status_code == 200, res
            assert len(outbox) == 1, outbox
            assert email in outbox[0].recipients, outbox[0]

    def test_create_no_payload(self):
        SETTINGS.PASSWORD_LOGIN = True
        res = self.client.post("/api/2/roles")
        assert res.status_code == 400, res

    def test_create_no_pass(self):
        SETTINGS.PASSWORD_LOGIN = True
        payload = dict(password="", code=self.fake.md5())
        res = self.client.post("/api/2/roles", data=payload)
        assert res.status_code == 400, res

    def test_create_no_code(self):
        SETTINGS.PASSWORD_LOGIN = True
        payload = dict(password=self.fake.password(), code="")
        res = self.client.post("/api/2/roles", data=payload)
        assert res.status_code == 400, res

    def test_create_registration_disabled(self):
        SETTINGS.PASSWORD_LOGIN = False
        email = self.fake.email()
        payload = dict(password=self.fake.password(), code=Role.SIGNATURE.dumps(email))
        res = self.client.post("/api/2/roles", data=payload)
        assert res.status_code == 403, res

    def test_create_short_pass(self):
        SETTINGS.PASSWORD_LOGIN = True
        email = self.fake.email()
        payload = dict(
            password=self.fake.password()[:3], code=Role.SIGNATURE.dumps(email)
        )
        res = self.client.post("/api/2/roles", data=payload)
        assert res.status_code == 400, res

    def test_create_bad_code(self):
        SETTINGS.PASSWORD_LOGIN = True
        payload = dict(password=self.fake.password(), code="asdasda")
        res = self.client.post("/api/2/roles", data=payload)
        assert res.status_code == 400, res

    def test_create_success(self):
        SETTINGS.PASSWORD_LOGIN = True
        email = self.fake.email()
        name = self.fake.name()
        password = self.fake.password()
        payload = dict(name=name, password=password, code=Role.SIGNATURE.dumps(email))
        res = self.client.post("/api/2/roles", data=payload)
        db.session.close()

        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json.get("email"), email)

        role = Role.by_email(email)
        self.assertIsNotNone(role)
        self.assertTrue(role.check_password(password))
        self.assertEqual(role.name, payload["name"])

    def test_create_on_existing_email(self):
        SETTINGS.PASSWORD_LOGIN = True
        email = self.fake.email()
        password = self.fake.password()
        payload = dict(
            email=email,
            name=self.fake.name(),
            password=password,
            code=Role.SIGNATURE.dumps(email),
        )

        RoleFactory.create(email=email)
        res = self.client.post("/api/2/roles", data=payload)

        self.assertEqual(res.status_code, 409)

    def test_roles_investigator_group(self):
        """Handling of role.is_investigator"""

        # default: no group set
        assert SETTINGS.INVESTIGATOR_GROUP is None

        # admin
        role, headers = self.login("investigator1", is_admin=True)
        assert role.is_admin
        assert role.is_investigator
        url = f"/api/2/roles/{role.id}"
        res = self.client.get(url, headers=headers)
        assert res.json["is_investigator"] is True

        # normal user
        role, headers = self.login("investigator2", is_admin=False)
        assert not role.is_admin
        assert role.is_investigator
        url = f"/api/2/roles/{role.id}"
        res = self.client.get(url, headers=headers)
        assert res.json["is_investigator"] is True

        # explicit group
        SETTINGS.INVESTIGATOR_GROUP = "investigator"

        # admin still investigator
        role, headers = self.login("investigator1", is_admin=True)
        assert role.is_admin
        assert role.is_investigator
        url = f"/api/2/roles/{role.id}"
        res = self.client.get(url, headers=headers)
        assert res.json["is_investigator"] is True

        # normal user not anymore
        role, headers = self.login("investigator2", is_admin=False)
        assert not role.is_admin
        assert not role.is_investigator
        url = f"/api/2/roles/{role.id}"
        res = self.client.get(url, headers=headers)
        assert res.json["is_investigator"] is False

        # add user to the group
        group = create_group("investigator")
        user_add(group.name, role.foreign_id)
        assert role.is_investigator
        res = self.client.get(url, headers=headers)
        assert res.json["is_investigator"] is True

        # reset
        SETTINGS.INVESTIGATOR_GROUP = None

    def test_roles_investigation_quota(self):
        """The investigation quota is only exposed on the user's own role"""
        role, headers = self.login("quota1")
        _, admin_headers = self.login("quota_admin", is_admin=True)

        # no group set: unlimited, unset values are stripped from the response
        res = self.client.get(f"/api/2/roles/{role.id}", headers=headers)
        assert "investigations_limit" not in res.json
        assert res.json["investigations_count"] == 0

        SETTINGS.INVESTIGATOR_GROUP = "investigator"
        res = self.client.get(f"/api/2/roles/{role.id}", headers=headers)
        assert res.json["investigations_limit"] == 3
        assert res.json["investigations_count"] == 0

        self.create_collection(creator=role, label="case", casefile=True)
        res = self.client.get(f"/api/2/roles/{role.id}", headers=headers)
        assert res.json["investigations_count"] == 1

        # not exposed when viewing someone else's role
        res = self.client.get(f"/api/2/roles/{role.id}", headers=admin_headers)
        assert "investigations_limit" not in res.json
        assert "investigations_count" not in res.json

        SETTINGS.INVESTIGATOR_GROUP = None
