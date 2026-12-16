import logging
import re
from typing import Any

from banal import ensure_list
from flask import request
from flask_babel import gettext
from followthemoney import model
from followthemoney.types import registry
from servicelayer import env

from aleph.core import url_for
from aleph.logic import resolver
from aleph.logic.entities import (
    check_write_entity,
    should_transcribe,
    should_translate,
    transliterate_values,
)
from aleph.logic.util import archive_url, collection_url, entity_url
from aleph.model import (
    Alert,
    Collection,
    Document,
    Entity,
    EntitySet,
    EntitySetItem,
    Events,
    Export,
    Role,
)
from aleph.procrastinate.queues import defer
from aleph.util import make_entity_proxy
from aleph.views.util import clean_object, jsonify

log = logging.getLogger(__name__)

TRACER_URI = env.get("REDIS_URL")
BASE64_ENCODED_PATTERN = re.compile(r"=\?{1}(.+)\?{1}([B|Q])\?{1}(.+)\?{1}=.*")
# Values beyond this per property are returned as plain IDs, not resolved
MAX_RESOLVE_VALUES = 1000


class Serializer(object):
    def __init__(self, nested=False, detail_view=False):
        self.nested = nested
        self.detail_view = detail_view

    def collect(self, obj):
        pass

    def _serialize(self, obj):
        return obj

    def _serialize_common(self, obj):
        id_ = obj.pop("id", None)
        if id_ is not None:
            obj["id"] = str(id_)
        obj.pop("_index", None)
        obj["writeable"] = False
        obj["links"] = {}
        obj = self._serialize(obj)
        return clean_object(obj)

    def queue(self, clazz, key, schema=None):
        if not self.nested:
            resolver.queue(request, clazz, key, schema=schema)

    def resolve(self, clazz, key, serializer=None):
        data = resolver.get(request, clazz, key)
        if data is not None and serializer is not None:
            serializer = serializer(nested=True)
            data = serializer.serialize(data)
        return data

    def serialize(self, obj):
        obj = self._to_dict(obj)
        if obj is not None:
            self.collect(obj)
            resolver.resolve(request)
            return self._serialize_common(obj)

    def serialize_many(self, objs):
        collected = []
        for obj in ensure_list(objs):
            obj = self._to_dict(obj)
            if obj is not None:
                self.collect(obj)
                collected.append(obj)
        resolver.resolve(request)
        serialized = []
        for obj in collected:
            obj = self._serialize_common(obj)
            if obj is not None:
                serialized.append(obj)
        return serialized

    def _to_dict(self, obj):
        if hasattr(obj, "to_dict"):
            obj = obj.to_dict()
        if hasattr(obj, "_asdict"):
            obj = obj._asdict()
        return obj

    @classmethod
    def jsonify(cls, obj, detail_view=False, **kwargs):
        data = cls(detail_view=detail_view).serialize(obj)
        return jsonify(data, **kwargs)

    @classmethod
    def jsonify_result(cls, result, extra=None, **kwargs):
        data = result.to_dict(serializer=cls)
        if extra is not None:
            data.update(extra)
        # Sometimes part of the result might be missing because of some
        # inconsistency (eg: a failed re-indexing, stale xref docs). We try
        # to spot those inconsistencies.
        total = data.get("total", 0)
        limit = data.get("limit", 0)
        offset = data.get("offset", 0)
        # Significant aggregation queries set ES size=0 (no hits) but still
        # have parser limit > 0 and facets present, so we skip when facets
        # are returned.
        if total > 0 and not data.get("results") and not data.get("facets"):
            if not (limit == 0 or offset >= total):
                log.error(f"Expected more results in the response: {data}")
                data = {
                    "status": "error",
                    "message": gettext(
                        "We found %(total)d results, but could not load them due "
                        "to a technical problem. Please check back later and if "
                        "the problem persists contact an Aleph administrator",
                        total=total,
                    ),
                }
                return jsonify(data, status=500)
        return jsonify(data, **kwargs)


class RoleSerializer(Serializer):
    def _serialize(self, obj):
        obj["links"] = {"self": url_for("roles_api.view", id=obj.get("id"))}
        obj["writeable"] = request.authz.can_write_role(obj.get("id"))
        obj["shallow"] = obj.get("shallow", True)
        if self.nested:
            obj.pop("api_key", None)

        if request.authz.logged_in and obj.get("id") == str(request.authz.id):
            role = request.authz.role
            obj["investigations_limit"] = role.investigations_limit
            obj["investigations_count"] = Collection.count_casefiles_by_creator(role.id)
        else:  # someone else is looking at that role, drop all sensitive data
            obj.pop("has_password", None)
            obj.pop("is_admin", None)
            obj.pop("is_muted", None)
            obj.pop("is_tester", None)
            obj.pop("is_blocked", None)
            obj.pop("api_key", None)
            obj.pop("email", None)
            obj.pop("locale", None)
            obj.pop("created_at", None)
            obj.pop("updated_at", None)
        if obj["type"] != Role.USER:
            obj.pop("api_key", None)
            obj.pop("email", None)
            obj.pop("locale", None)
        obj.pop("password", None)
        return obj


class AlertSerializer(Serializer):
    def _serialize(self, obj):
        obj["links"] = {"self": url_for("alerts_api.view", alert_id=obj.get("id"))}
        role_id = obj.pop("role_id", None)
        obj["writeable"] = request.authz.can_write_role(role_id)
        return obj


class CollectionSerializer(Serializer):
    def collect(self, obj):
        self.queue(Role, obj.get("creator_id"))
        for role_id in ensure_list(obj.get("team_id")):
            if request.authz.can_read_role(role_id):
                self.queue(Role, role_id)

    def _serialize(self, obj):
        pk = obj.get("id")
        authz = request.authz if obj.get("secret") else None
        can_write = request.authz.can(pk, request.authz.WRITE)
        obj["links"] = {
            "self": url_for("collections_api.view", collection_id=pk),
            "xref_export": url_for("xref_api.export", collection_id=pk, _authz=authz),
            "reconcile": url_for("reconcile_api.reconcile", collection_id=pk),
            "ui": collection_url(pk),
        }
        obj["shallow"] = obj.get("shallow", True)
        obj["writeable"] = not obj.get("external") and can_write
        obj["shareable"] = can_write
        creator_id = obj.pop("creator_id", None)
        obj["creator"] = self.resolve(Role, creator_id, RoleSerializer)
        obj["team"] = []
        for role_id in ensure_list(obj.pop("team_id", [])):
            if request.authz.can_read_role(role_id):
                role = self.resolve(Role, role_id, RoleSerializer)
                obj["team"].append(role)
        return obj


class PermissionSerializer(Serializer):
    def collect(self, obj):
        self.queue(Role, obj.get("role_id"))

    def _serialize(self, obj):
        obj.pop("collection_id", None)
        role_id = obj.pop("role_id", None)
        obj["writeable"] = request.authz.can_read_role(role_id)  # wat
        obj["role"] = self.resolve(Role, role_id, RoleSerializer)
        return obj


class EntitySerializer(Serializer):
    def __init__(
        self, nested: bool = False, detail_view: bool = False, dehydrate: bool = False
    ) -> None:
        super().__init__(nested=nested, detail_view=detail_view)
        self.dehydrate = dehydrate

    def resolve_inline(self, entity_id: str) -> dict[str, Any] | None:
        """Entities inlined as property values are always dehydrated."""
        data = resolver.get(request, Entity, entity_id)
        if data is None:
            return None
        serializer = EntitySerializer(nested=True, dehydrate=True)
        return serializer.serialize(dict(data))

    def collect(self, obj: dict[str, Any]) -> None:
        self.queue(Collection, obj.get("collection_id"))
        self.queue(Role, obj.get("role_id"))
        schema = model.get(obj.get("schema"))
        if schema is None or self.nested:  # FIXME what does that
            return
        properties = obj.get("properties", {})
        for name, values in properties.items():
            prop = schema.get(name)
            if prop is None or prop.type != registry.entity:
                continue
            prop_range = prop.range
            if prop_range is not None and prop_range.is_a(Document.SCHEMA):
                prop_range = model.get(Document.SCHEMA)
            for value in ensure_list(values)[:MAX_RESOLVE_VALUES]:
                self.queue(Entity, value, schema=prop_range)

    def _serialize(self, obj):  # noqa: C901
        proxy = make_entity_proxy(dict(obj))
        if self.dehydrate:
            keep = {*proxy.schema.caption, *proxy.schema.featured}
            for name in list(proxy.properties):
                if name not in keep:
                    proxy.pop(name)
        properties = {}
        for prop, value in proxy.itervalues():
            properties.setdefault(prop.name, [])
            if prop.type == registry.entity and not self.nested:
                entity = self.resolve_inline(value)
                if entity is not None:
                    entity["shallow"] = True
                    value = entity
            if value is not None:
                if type(value) is str and BASE64_ENCODED_PATTERN.search(value):
                    continue
                properties[prop.name].append(value)
        obj["properties"] = properties
        links = {
            "self": url_for("entities_api.view", entity_id=proxy.id),
            "expand": url_for("entities_api.expand", entity_id=proxy.id),
            "tags": url_for("entities_api.tags", entity_id=proxy.id),
            "ui": entity_url(proxy.id),
        }

        if self.detail_view and proxy.schema.is_a(Document.SCHEMA):
            # Don't embed short-lived signed archive URLs into the payload,
            # as browsers cache it and the links go stale. Instead, link to
            # the resolve endpoint which checks permissions at request time
            # and redirects to a freshly signed archive URL.
            for link, prop in (
                ("file", "contentHash"),
                ("pdf", "pdfHash"),
                ("csv", "csvHash"),
            ):
                if proxy.first(prop, quiet=True):
                    links[link] = url_for(
                        "archive_api.resolve",
                        _query=[("entity", proxy.id), ("prop", prop)],
                    )

        collection = obj.get("collection") or {}
        coll_id = obj.pop("collection_id", collection.get("id"))
        # This is a last resort catcher for entities nested in other
        # entities that get resolved without regard for authz.
        if not request.authz.can(coll_id, request.authz.READ):
            return None
        obj["collection"] = self.resolve(Collection, coll_id, CollectionSerializer)
        role_id = obj.pop("role_id", None)
        # FIXME: some real world ES docs have an array here, we don't know why
        # currently. If there is ever a bug, this _could_ solve it:
        # if is_listish(role_id):
        #     if len(ensure_list(role_id)) == 1:
        #         role_id = role_id[0]
        obj["role"] = self.resolve(Role, role_id, RoleSerializer)
        obj["links"] = links
        obj["latinized"] = transliterate_values(proxy)
        obj["writeable"] = check_write_entity(obj, request.authz)
        obj["shallow"] = obj.get("shallow", True)
        # Phasing out multi-values here (2021-01):
        obj["created_at"] = min(ensure_list(obj.get("created_at")), default=None)
        obj["updated_at"] = max(ensure_list(obj.get("updated_at")), default=None)
        # nk-style processing metadata
        obj["first_seen"] = min(ensure_list(obj.get("first_seen")), default=None)
        obj["last_seen"] = max(ensure_list(obj.get("last_seen")), default=None)
        obj["last_change"] = max(ensure_list(obj.get("last_change")), default=None)

        # Adding processing triggers and status for documents only (detail view)
        if self.detail_view and proxy.schema.is_a(Document.SCHEMA):
            if should_transcribe(proxy):
                links["transcribe"] = url_for(
                    "entities_api.transcribe", entity_id=proxy.id
                )
            if should_translate(
                obj["collection"]["id"], obj["collection"]["foreign_id"], proxy
            ):
                links["translate"] = url_for(
                    "entities_api.translate", entity_id=proxy.id
                )

            dataset = "collection_%s" % obj["collection"]["id"]
            tracer = defer.tasks.translate.get_tracer(dataset, TRACER_URI)
            obj["processing_status"] = {"translate": tracer.is_processing(obj["id"])}

        return obj


class XrefSerializer(Serializer):
    def collect(self, obj):
        matchable = tuple([s for s in model if s.matchable])
        self.queue(Entity, obj.get("entity_id"), matchable)
        self.queue(Entity, obj.get("match_id"), matchable)
        self.queue(Collection, obj.get("collection_id"))
        self.queue(Collection, obj.pop("match_collection_id"))

    def _serialize(self, obj):
        entity_id = obj.pop("entity_id")
        obj["entity"] = self.resolve(Entity, entity_id, EntitySerializer)
        match_id = obj.pop("match_id")
        obj["match"] = self.resolve(Entity, match_id, EntitySerializer)
        collection_id = obj.get("collection_id")
        obj["writeable"] = request.authz.can(collection_id, request.authz.WRITE)
        if obj["entity"] and obj["match"]:
            return obj
        log.warning(
            "Dropping xref result: entity=%s (resolved=%s) match=%s (resolved=%s)",
            entity_id,
            bool(obj["entity"]),
            match_id,
            bool(obj["match"]),
        )


class SimilarSerializer(Serializer):
    def collect(self, obj):
        EntitySerializer().collect(obj.get("entity", {}))

    def _serialize(self, obj):
        entity = obj.get("entity", {})
        obj["entity"] = EntitySerializer().serialize(entity)
        collection_id = obj.pop("collection_id")
        obj["writeable"] = request.authz.can(collection_id, request.authz.WRITE)
        return obj


class ExportSerializer(Serializer):
    def _serialize(self, obj):
        if obj.get("content_hash") and not obj.get("deleted"):
            url = archive_url(
                obj.get("content_hash"),
                file_name=obj.get("file_name"),
                mime_type=obj.get("mime_type"),
                role_id=request.authz.id,
            )
            obj["links"] = {"download": url}
        return obj


class EntitySetSerializer(Serializer):
    def collect(self, obj):
        self.queue(Collection, obj.get("collection_id"))
        self.queue(Role, obj.get("role_id"))

    def _serialize(self, obj):
        collection_id = obj.pop("collection_id", None)
        obj["shallow"] = obj.get("shallow", True)
        obj["writeable"] = request.authz.can(collection_id, request.authz.WRITE)
        obj["collection"] = self.resolve(
            Collection, collection_id, CollectionSerializer
        )
        role_id = obj.get("role_id", None)
        obj["role"] = self.resolve(Role, role_id, RoleSerializer)
        return obj


class EntitySetItemSerializer(Serializer):
    def collect(self, obj):
        self.queue(Collection, obj.get("collection_id"))
        self.queue(Entity, obj.get("entity_id"))

    def _serialize(self, obj):
        coll_id = obj.pop("collection_id", None)
        # Should never come into effect:
        if not request.authz.can(coll_id, request.authz.READ):
            return None
        entity_id = obj.pop("entity_id", None)
        obj["entity"] = self.resolve(Entity, entity_id, EntitySerializer)
        obj["collection"] = self.resolve(Collection, coll_id, CollectionSerializer)
        esi_coll_id = obj.get("entityset_collection_id")
        obj["writeable"] = request.authz.can(esi_coll_id, request.authz.WRITE)
        return obj


class ProfileSerializer(Serializer):
    def collect(self, obj):
        self.queue(Collection, obj.get("collection_id"))

    def _serialize(self, obj):
        collection_id = obj.pop("collection_id", None)
        obj["writeable"] = request.authz.can(collection_id, request.authz.WRITE)
        obj["shallow"] = obj.get("shallow", True)
        obj["collection"] = self.resolve(
            Collection, collection_id, CollectionSerializer
        )
        proxy = obj.pop("merged")
        data = proxy.to_dict()
        data["latinized"] = transliterate_values(proxy)
        obj["merged"] = data
        items = obj.pop("items", [])
        entities = [i.get("entity") for i in items]
        obj["entities"] = [e.get("id") for e in entities if e is not None]
        obj.pop("proxies", None)
        return obj


class NotificationSerializer(Serializer):
    SERIALIZERS = {
        Alert: AlertSerializer,
        Entity: EntitySerializer,
        Collection: CollectionSerializer,
        EntitySet: EntitySetSerializer,
        EntitySetItem: EntitySetItemSerializer,
        Role: RoleSerializer,
        Export: ExportSerializer,
    }

    def collect(self, obj):
        self.queue(Role, obj.get("actor_id"))
        event = Events.get(obj.get("event"))
        if event is not None:
            for name, clazz in event.params.items():
                key = obj.get("params", {}).get(name)
                self.queue(clazz, key, Entity.THING)

    def _serialize(self, obj):
        event = Events.get(obj.get("event"))
        if event is None:
            return None
        params = {"actor": self.resolve(Role, obj.get("actor_id"), RoleSerializer)}
        for name, clazz in event.params.items():
            key = obj.get("params", {}).get(name)
            serializer = self.SERIALIZERS.get(clazz)
            params[name] = self.resolve(clazz, key, serializer)
        obj["params"] = params
        obj["event"] = event.to_dict()
        return obj


class MappingSerializer(Serializer):
    def collect(self, obj):
        self.queue(EntitySet, obj.get("entityset_id"))
        self.queue(Entity, obj.get("table_id"))

    def _serialize(self, obj):
        obj["links"] = {}
        entityset_id = obj.pop("entityset_id", None)
        obj["entityset"] = self.resolve(EntitySet, entityset_id, EntitySetSerializer)
        obj["table"] = self.resolve(Entity, obj.get("table_id", None), EntitySerializer)
        return obj


class BookmarkSerializer(Serializer):
    def collect(self, obj):
        self.queue(Entity, obj.get("entity_id"))

    def _serialize(self, obj):
        obj["entity"] = self.resolve(Entity, obj.get("entity_id"), EntitySerializer)

        # Entity could not be resolved, for example because it has been
        # removed or permissions have changed.
        if not obj["entity"]:
            return None

        obj["id"] = obj["entity"]["id"]
        obj.pop("entity_id", None)
        obj.pop("collection_id", None)
        obj.pop("writeable", None)
        return obj


class TagSerializer(Serializer):
    def collect(self, obj):
        self.queue(Entity, obj.get("entity_id"))
        self.queue(Role, obj.get("role_id"))

    def _serialize(self, obj):
        obj["entity"] = self.resolve(Entity, obj.get("entity_id"), EntitySerializer)
        obj["role"] = self.resolve(Role, obj.get("role_id"), RoleSerializer)

        return obj
