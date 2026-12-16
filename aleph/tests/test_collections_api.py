import json

import pytest
from followthemoney.exc import InvalidData

from aleph.authz import Authz
from aleph.core import db
from aleph.logic.aggregator import get_aggregator
from aleph.logic.collections import compute_collection, update_collection
from aleph.logic.roles import create_group, user_add
from aleph.model import Collection, EntitySet
from aleph.model.role import Role
from aleph.settings import SETTINGS
from aleph.tests.util import JSON, TestCase
from aleph.views.util import validate

# import os


class CollectionsApiTestCase(TestCase):
    def setUp(self):
        super(CollectionsApiTestCase, self).setUp()
        self.rolex = self.create_user(foreign_id="user_3")
        self.col = self.create_collection(
            label="Test Collection",
            foreign_id="test_coll_entities_api",
            category="leak",
            countries=["us"],
            languages=["eng"],
        )
        self.ent = self.create_entity(
            {
                "schema": "Person",
                "properties": {"name": "Winnie the Pooh", "country": "za"},
            },
            self.col,
        )
        db.session.add(self.ent)
        db.session.commit()

    def test_index(self):
        res = self.client.get("/api/2/collections")
        assert res.status_code == 200, res
        assert res.json["total"] == 0, res.json

        SETTINGS.REQUIRE_LOGGED_IN = True
        res = self.client.get("/api/2/collections")
        assert res.status_code == 403, res
        SETTINGS.REQUIRE_LOGGED_IN = False

        _, headers = self.login(is_admin=True)
        res = self.client.get("/api/2/collections", headers=headers)
        assert res.status_code == 200, res
        assert res.json["total"] == 1, res.json
        assert res.json["results"][0]["languages"] == ["eng"], res.json
        assert res.json["results"][0]["countries"] == ["us"], res.json
        assert validate(res.json["results"][0], "Collection")

    def test_index_fuzzy_search(self):
        _, headers = self.login(is_admin=True)

        # Note the typo in "Colection"
        res = self.client.get("/api/2/collections?q=Test Colection", headers=headers)

        assert res.status_code == 200, res
        assert res.json["total"] == 1, res.json
        assert res.json["results"][0]["label"] == "Test Collection"

    def test_index_advanced_search(self):
        _, headers = self.login(is_admin=True)
        self.col = self.create_collection(
            label="OpenContracting",
            category="procurement",
        )

        res = self.client.get("/api/2/collections?q=Open*", headers=headers)

        assert res.status_code == 200, res
        assert res.json["total"] == 1, res.json
        assert res.json["results"][0]["label"] == "OpenContracting"

    def test_sitemap(self):
        res = self.client.get("/api/2/sitemap.xml")
        assert res.status_code == 200, res
        assert b"<loc>" not in res.data, res.data
        self.grant_publish(self.col)
        res = self.client.get("/api/2/sitemap.xml")
        assert b"<loc>" in res.data, res.data

    def test_view(self):
        res = self.client.get("/api/2/collections/%s" % self.col.id)
        assert res.status_code == 403, res
        _, headers = self.login(is_admin=True)
        res = self.client.get("/api/2/collections/%s" % self.col.id, headers=headers)
        assert res.status_code == 200, res
        assert "test_coll" in res.json["foreign_id"], res.json
        assert "Winnie" not in res.json["label"], res.json
        assert validate(res.json, "Collection")

    def test_update_valid(self):
        _, headers = self.login(is_admin=True)
        url = "/api/2/collections/%s" % self.col.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res

        data = res.json
        data["label"] = "Collected Collection"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 200, res.json
        assert "Collected" in res.json["label"], res.json
        assert validate(res.json, "Collection")

    def test_create_casefile_flag(self):
        _, headers = self.login(is_admin=True)
        url = "/api/2/collections"

        # openaleph-client sends `casefile` alongside a default category, which
        # would otherwise win for admins and turn the case into a dataset.
        data = {"foreign_id": "case", "label": "Case", "casefile": True}
        data["category"] = "other"
        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 200, res.json
        assert res.json["category"] == "casefile", res.json
        assert res.json["casefile"] is True, res.json

        # Without the flag, the category is still honoured for admins.
        data = {"foreign_id": "dataset", "label": "Data", "casefile": False}
        data["category"] = "other"
        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 200, res.json
        assert res.json["category"] == "other", res.json
        assert res.json["casefile"] is False, res.json

        # Non-admins keep creating casefiles regardless of the flag.
        _, headers_user = self.login("non_admin")
        data = {"foreign_id": "user_case", "label": "Case", "casefile": False}
        data["category"] = "other"
        res = self.client.post(url, json=data, headers=headers_user)
        assert res.status_code == 200, res.json
        assert res.json["category"] == "casefile", res.json

        # An external collection can never be a casefile.
        data = {"foreign_id": "ext", "label": "Ext", "casefile": True}
        data["external"] = True
        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 400, res.json

    def test_create_foreign_id(self):
        role, headers = self.login()
        _, headers_other = self.login(foreign_id="other")
        collection = self.create_collection(foreign_id="foo", label="foo", creator=role)

        url = "/api/2/collections"
        data = {"foreign_id": "foo", "label": "bar"}

        res = self.client.post(url, json=data, headers=headers_other)
        assert res.status_code == 400

        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 400

        # Sanity check: The collection label is still the original one
        collection_url = f"/api/2/collections/{collection.id}"
        res = self.client.get(collection_url, headers=headers)
        assert res.json["foreign_id"] == "foo"
        assert res.json["label"] == "foo"

        # After deleting the collection, a new collection with the foreign ID
        # can be created by the creator of the original collection
        res = self.client.delete(collection_url, headers=headers)
        assert res.status_code == 204

        res = self.client.post(url, json=data, headers=headers_other)
        assert res.status_code == 400

        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 200

        res = self.client.get(collection_url, headers=headers)
        assert res.json["foreign_id"] == "foo"
        assert res.json["label"] == "bar"

    def test_update_no_label(self):
        _, headers = self.login(is_admin=True)
        url = "/api/2/collections/%s" % self.col.id
        res = self.client.get(url, headers=headers)
        data = res.json
        data["label"] = ""
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 400, res.json

        res = self.client.get(url, headers=headers)
        data = res.json
        data["category"] = "banana"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 400, res.json

    def test_delete(self):
        _, headers = self.login(is_admin=True)
        url = "/api/2/collections/%s" % self.col.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        res = self.client.delete(url, headers=headers)
        assert res.status_code == 204, res
        res = self.client.get(url, headers=headers)
        assert res.status_code == 404, res

    def test_bulk_api(self):
        _, headers = self.login(is_admin=True)
        data = json.dumps(
            [
                {
                    "id": "4345800498380953840",
                    "schema": "Person",
                    "properties": {"name": "Osama bin Laden"},
                },
                {
                    "id": "7598743983789743598",
                    "schema": "Person",
                    "properties": {"name": "Osama bin Laden"},
                },
            ]
        )
        url = "/api/2/collections/%s/_bulk" % self.col.id
        res = self.client.post(url, data=data)
        assert res.status_code == 403, res
        res = self.client.post(url, headers=headers, data=data)
        assert res.status_code == 204, res
        query = "/api/2/entities?filter:schemata=Thing&filter:collection_id=%s"
        query = query % self.col.id
        res = self.client.get(query, headers=headers)
        assert res.json["total"] == 2, res.json
        data = [{"schema": "Person", "properties": {"name": "Osama bin Laden"}}]
        res = self.client.post(url, headers=headers, data=json.dumps(data))
        assert res.status_code == 400, res
        res = self.client.get(query, headers=headers)
        assert res.json["total"] == 2, res.json
        data = [
            {
                "id": "7598743983789743598",
                "schema": "Lollipop",
                "properties": {"name": "Osama bin Laden"},
            }
        ]
        res = self.client.post(url, headers=headers, data=json.dumps(data))
        assert res.status_code == 400, res

    def test_bulk_api_flags(self):
        _, headers = self.login(is_admin=True)
        data = json.dumps(
            [
                {
                    "id": "4345800498380953840",
                    "schema": "LegalEntity",
                    "properties": {"name": "Barbra W. Vaughn", "phone": "+19046426847"},
                },
                {
                    "id": "7598743983789743598",
                    "schema": "LegalEntity",
                    "properties": {"name": "Marion C. Bostic", "phone": "123456"},
                },
            ]
        )
        url = "/api/2/collections/%s/_bulk?clean=False" % self.col.id
        res = self.client.post(url, headers=headers, data=data)
        assert res.status_code == 204, res
        query = "/api/2/entities?filter:schemata=LegalEntity&filter:collection_id=%s"
        query = query % self.col.id
        res = self.client.get(query, headers=headers)
        assert "phone" in res.json["results"][0]["properties"], res.json
        assert "phone" in res.json["results"][1]["properties"], res.json
        url = "/api/2/collections/%s/_bulk" % self.col.id
        res = self.client.post(url, headers=headers, data=data)
        assert res.status_code == 204, res
        query = "/api/2/entities?filter:schemata=LegalEntity&filter:collection_id=%s"
        query = query % self.col.id
        res = self.client.get(query, headers=headers)
        assert "phone" in res.json["results"][0]["properties"], res.json
        assert "phone" not in res.json["results"][1]["properties"], res.json

    def test_bulk_entitysets_api(self):
        role, headers = self.login(is_admin=True)
        authz = Authz.from_role(role)
        data = {"type": EntitySet.LIST, "label": "Foo"}
        eset = EntitySet.create(data, self.col, authz)
        db.session.commit()
        eset_id = eset.id
        data = json.dumps(
            [
                {
                    "id": "4345800498380953840",
                    "schema": "Person",
                    "properties": {"name": "Osama bin Laden"},
                },
                {
                    "id": "7598743983789743598",
                    "schema": "Person",
                    "properties": {"name": "Osama bin Laden"},
                },
            ]
        )
        url = "/api/2/collections/%s/_bulk?entityset_id=%s" % (self.col.id, eset_id)
        res = self.client.post(url, headers=headers, data=data)
        assert res.status_code == 204, res
        query = "/api/2/entitysets/%s/entities?filter:schema=Person" % eset_id
        res = self.client.get(query, headers=headers)
        assert res.json["total"] == 2, res.json

    def test_statistics(self):
        self.load_fixtures()
        compute_collection(self.private_coll, sync=True)
        _, headers = self.login(is_admin=True)
        url = "/api/2/collections/%s" % self.private_coll.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        stats = res.json["statistics"]
        assert "Folder" in stats["schema"]["values"], stats
        assert "vladimir_l@example.com" in stats["emails"]["values"], stats

    def test_status(self):
        # FIXME mock this, then the last test can run
        # os.environ["OPENALEPH_INGEST_DEFER"] = "1"
        # os.environ["PROCRASTINATE_SYNC"] = "0"

        _, headers = self.login(is_admin=True)
        url = "/api/2/collections/%s/status" % self.col.id
        res = self.client.get(url)
        assert res.status_code == 403, res

        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert 0 == res.json["todo"], res.json

        meta = {
            "countries": ["de", "us"],
            "languages": ["eng"],
            "mime_type": "text/csv",
            "source_url": "http://pudo.org/experts.csv",
            "collection_id": self.col.id,
        }
        csv_path = self.get_fixture_path("experts.csv")
        data = {
            "meta": json.dumps(meta),
            "foo": open(csv_path, "rb"),
        }
        ingest_url = "/api/2/collections/%s/ingest" % self.col.id
        res = self.client.post(ingest_url, data=data, headers=headers)
        assert res.status_code == 201, res

        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        # FIXME procrastinate status (see above)
        # assert 1 == res.json["todo"], res.json
        assert validate(res.json, "CollectionStatus")

        res = self.client.delete(url)
        assert res.status_code == 403, res

        res = self.client.delete(url, headers=headers)
        assert res.status_code == 204, res
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert 0 == res.json["todo"], res.json

    def test_collection_taggable_field(self):
        _, headers = self.login(is_admin=True)

        # Test that collection has taggable field in response
        url = "/api/2/collections/%s" % self.col.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert "taggable" in res.json
        assert res.json["taggable"] is False  # Default should be False

        # Test creating a collection with taggable=True
        create_data = {
            "label": "Taggable Collection",
            "foreign_id": "taggable_test",
            "taggable": True,
        }
        res = self.client.post("/api/2/collections", json=create_data, headers=headers)
        assert res.status_code == 200, res
        assert res.json["taggable"] is True
        collection_id = res.json["id"]

        # Test updating taggable field
        update_url = "/api/2/collections/%s" % collection_id
        res = self.client.get(update_url, headers=headers)
        data = res.json
        assert data["taggable"] is True
        data["taggable"] = False

        res = self.client.post(update_url, json=data, headers=headers)
        assert res.status_code == 200, res
        assert res.json["taggable"] is False

        # Verify the change persisted
        res = self.client.get(update_url, headers=headers)
        assert res.status_code == 200, res
        assert res.json["taggable"] is False

    def test_external_collection(self):
        _, headers = self.login(is_admin=True)

        # Default: external is False and collection is writeable
        url = "/api/2/collections/%s" % self.col.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert res.json["external"] is False
        assert res.json["writeable"] is True

        # create external collection
        self.col_external = self.create_collection(
            creator=Role.load_cli_user(),  # admin
            label="External Collection",
            foreign_id="test_coll_external",
            category="leak",
            countries=["us"],
            languages=["eng"],
            external=True,
        )

        # collection is not writeable for admin
        url = "/api/2/collections/%s" % self.col_external.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert res.json["external"] is True
        assert res.json["writeable"] is False

        # Admin still can update external collection metadata via api
        data = res.json
        data["label"] = "New label"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 200, res

        # but not change to casefile
        data = res.json
        data["category"] = "casefile"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 400, res

        # Admin still can bulk write to external collection
        bulk_url = "/api/2/collections/%s/_bulk" % self.col_external.id
        bulk_data = json.dumps(
            [
                {
                    "id": "1234567890",
                    "schema": "Person",
                    "properties": {"name": "Test"},
                },
            ]
        )
        res = self.client.post(bulk_url, headers=headers, data=bulk_data)
        assert res.status_code == 204, res

        # external collections bulk write goes straight to index, so no ftm
        # store was populated:
        aggregator = get_aggregator(self.col_external)
        assert len(list(aggregator.iterate())) == 0

        # Can't create "external casefile" via db path
        with pytest.raises(InvalidData, match="casefile"):
            self.create_collection(
                creator=Role.load_cli_user(),  # admin
                label="External Collection",
                foreign_id="test_coll_external_casefile",
                category="casefile",
                countries=["us"],
                languages=["eng"],
                external=True,
            )

        # Admin can delete external collection
        res = self.client.delete(url, headers=headers)
        assert res.status_code == 204, res

    def test_external_collection_non_admin(self):
        role, headers = self.login()
        self.grant(self.col, role, True, True)

        # Verify user can write before setting external
        url = "/api/2/collections/%s" % self.col.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert res.json["writeable"] is True

        # Can bulk import
        bulk_url = "/api/2/collections/%s/_bulk" % self.col.id
        bulk_data = json.dumps(
            [
                {
                    "id": "1234567890",
                    "schema": "Person",
                    "properties": {"name": "Test"},
                },
            ]
        )
        res = self.client.post(bulk_url, headers=headers, data=bulk_data)
        assert res.status_code == 204, res

        # Set external=True
        self.col.external = True
        db.session.add(self.col)
        db.session.commit()
        update_collection(self.col, sync=True)  # sync with index

        # Non-admin user cannot write to external collection
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert res.json["writeable"] is False
        assert res.json["external"] is True

        data = res.json
        data["label"] = "Should Not Work"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 403, res

        # Non-Admin now can't bulk write to external collection
        bulk_url = "/api/2/collections/%s/_bulk" % self.col.id
        bulk_data = json.dumps(
            [
                {
                    "id": "1234567890",
                    "schema": "Person",
                    "properties": {"name": "Test"},
                },
            ]
        )
        res = self.client.post(bulk_url, headers=headers, data=bulk_data)
        assert res.status_code == 403, res

    def test_lakehouse_uri(self):
        _, headers = self.login(is_admin=True)

        # Default: no lakehouse uri on a collection that is not external
        url = "/api/2/collections/%s" % self.col.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert res.json["external"] is False
        assert "lakehouse_uri" not in res.json

        # make collection non-casefile
        data = res.json
        data["category"] = "other"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 200

        # A lakehouse uri requires an external collection
        data["lakehouse_uri"] = "s3://lakehouse/test_coll"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 400, res

        # ... it can be set within the same update that makes it external
        data["external"] = True
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 200, res
        assert res.json["external"] is True
        assert res.json["lakehouse_uri"] == "s3://lakehouse/test_coll"

        # ... and it survives updates of other metadata
        data = res.json
        data["label"] = "New label"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 200, res
        assert res.json["lakehouse_uri"] == "s3://lakehouse/test_coll"

        # It is set on the external collection
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        assert res.json["lakehouse_uri"] == "s3://lakehouse/test_coll"
        assert validate(res.json, "Collection")

        # The lakehouse uri can't stay when the collection is not external
        data = res.json
        data["external"] = False
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 400, res

        # ... but both can be unset within the same update
        data.pop("lakehouse_uri")
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 200, res
        assert res.json["external"] is False
        assert "lakehouse_uri" not in res.json

    def test_lakehouse_uri_create(self):
        _, headers = self.login(is_admin=True)
        url = "/api/2/collections"

        # Can't create a collection with a lakehouse uri if it's not external
        data = {
            "foreign_id": "lakehouse",
            "label": "Lakehouse",
            "category": "leak",
            "lakehouse_uri": "s3://lakehouse/lakehouse",
        }
        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 400, res.json

        # ... but an external one
        data["foreign_id"] = "lakehouse_external"
        data["external"] = True
        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 200, res.json
        assert res.json["external"] is True
        assert res.json["lakehouse_uri"] == "s3://lakehouse/lakehouse"

        # Same via the db path
        collection = self.create_collection(
            creator=Role.load_cli_user(),  # admin
            label="External Collection",
            foreign_id="test_coll_lakehouse",
            category="leak",
            countries=["us"],
            languages=["eng"],
            external=True,
            lakehouse_uri="s3://lakehouse/test_coll_lakehouse",
        )
        assert collection.lakehouse_uri == "s3://lakehouse/test_coll_lakehouse"

        # Can't create a non-external "lakehouse" collection via db path
        with pytest.raises(InvalidData, match="lakehouse_uri"):
            self.create_collection(
                creator=Role.load_cli_user(),  # admin
                label="Lakehouse Collection",
                foreign_id="test_coll_lakehouse_internal",
                category="leak",
                countries=["us"],
                languages=["eng"],
                lakehouse_uri="s3://lakehouse/nope",
            )

    def test_lakehouse_uri_non_admin(self):
        role, headers = self.login()
        self.grant(self.col, role, True, True)

        # Non-admins can't set a lakehouse uri, it is ignored
        url = "/api/2/collections/%s" % self.col.id
        res = self.client.get(url, headers=headers)
        assert res.status_code == 200, res
        data = res.json
        data["lakehouse_uri"] = "s3://lakehouse/test_coll"
        res = self.client.post(
            url, data=json.dumps(data), headers=headers, content_type=JSON
        )
        assert res.status_code == 200, res
        assert "lakehouse_uri" not in res.json

        # Same on creation
        data = {
            "foreign_id": "lakehouse",
            "label": "Lakehouse",
            "lakehouse_uri": "s3://lakehouse/lakehouse",
        }
        res = self.client.post("/api/2/collections", json=data, headers=headers)
        assert res.status_code == 200, res.json
        assert "lakehouse_uri" not in res.json

    def test_collection_create_restricted(self):
        """Only "investigators" can create collections"""

        SETTINGS.INVESTIGATOR_GROUP = "investigator"

        role, headers = self.login()
        assert not role.is_investigator
        assert not role.is_admin

        url = "/api/2/collections"
        data = {"foreign_id": "cannot_create_this", "label": "bar"}

        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 403

        SETTINGS.INVESTIGATOR_GROUP = None

        # if no group set, everyone is allowed
        role, headers = self.login()
        assert role.is_investigator
        assert not role.is_admin
        res = self.client.post(url, json=data, headers=headers)
        assert res.status_code == 200

    def test_collection_create_limited(self):
        """Investigators may only own a limited number of investigations"""

        SETTINGS.INVESTIGATOR_GROUP = "investigator"
        SETTINGS.INVESTIGATOR_MAX_INVESTIGATIONS = 2

        role, headers = self.login("limited")
        group = create_group("investigator")
        user_add(group.name, role.foreign_id)
        assert role.is_investigator
        assert role.investigations_limit == 2

        url = "/api/2/collections"
        res = self.client.post(url, json={"label": "one"}, headers=headers)
        assert res.status_code == 200, res.json
        res = self.client.post(url, json={"label": "two"}, headers=headers)
        assert res.status_code == 200, res.json
        second_id = res.json["id"]
        res = self.client.post(url, json={"label": "three"}, headers=headers)
        assert res.status_code == 403, res.json
        assert "maximum number of investigations" in res.json["message"]

        # own role exposes the quota
        res = self.client.get(f"/api/2/roles/{role.id}", headers=headers)
        assert res.json["investigations_limit"] == 2
        assert res.json["investigations_count"] == 2

        # deleting an investigation frees a slot
        res = self.client.delete(f"{url}/{second_id}?sync=true", headers=headers)
        assert res.status_code == 204, res.json
        res = self.client.post(url, json={"label": "three"}, headers=headers)
        assert res.status_code == 200, res.json

        # zero means unlimited
        SETTINGS.INVESTIGATOR_MAX_INVESTIGATIONS = 0
        assert role.investigations_limit is None
        res = self.client.post(url, json={"label": "four"}, headers=headers)
        assert res.status_code == 200, res.json

        # admins are never limited
        SETTINGS.INVESTIGATOR_MAX_INVESTIGATIONS = 1
        admin, admin_headers = self.login("limited_admin", is_admin=True)
        assert admin.investigations_limit is None
        for label in ("admin one", "admin two"):
            res = self.client.post(url, json={"label": label}, headers=admin_headers)
            assert res.status_code == 200, res.json

        # without an investigator group the limit is ignored
        SETTINGS.INVESTIGATOR_GROUP = None
        assert role.investigations_limit is None
        res = self.client.post(url, json={"label": "five"}, headers=headers)
        assert res.status_code == 200, res.json

        # reset
        SETTINGS.INVESTIGATOR_MAX_INVESTIGATIONS = 3

    def test_collection_count_casefiles_by_creator(self):
        role = self.create_user("counter")
        assert Collection.count_casefiles_by_creator(role.id) == 0
        self.create_collection(creator=role, label="case", casefile=True)
        self.create_collection(creator=role, label="case 2", casefile=True)
        assert Collection.count_casefiles_by_creator(role.id) == 2
        other = self.create_user("other_counter")
        self.create_collection(creator=other, label="other case", casefile=True)
        assert Collection.count_casefiles_by_creator(role.id) == 2
        assert Collection.count_casefiles_by_creator(other.id) == 1
