import logging
import os

import yaml
from apispec import APISpec
from apispec_webframeworks.flask import FlaskPlugin
from flask import Flask
from jsonschema import Draft4Validator, RefResolver

from aleph import __version__
from aleph.settings import SETTINGS
from aleph.validation.formats import checker
from aleph.validation.spec import spec_docs, spec_info, spec_tags
from aleph.validation.util import to_jsonschema

URI = "https://schema.alephdata.org/"
SCHEMA_DIR = os.path.join(os.path.dirname(__file__), "schema")

log = logging.getLogger(__name__)

# these Flask views don't appear in the API spec docs
OPENAPI_EXCLUDED_VIEWS = (
    "static",
    "base_api.openapi",
    "base_api.api_v1_message",
    "sessions_api.oauth_callback",
)


def get_schemata():
    """Load all validation schemata and return a dict of them."""
    # Are being snobs about the plural of 'schema'?
    # Damn fucking right we are.
    schemata = {}
    for file_name in os.listdir(SCHEMA_DIR):
        file_path = os.path.join(SCHEMA_DIR, file_name)
        data = yaml.safe_load(open(file_path, "r"))
        schemata.update(data)
    return schemata


def get_openapi_spec(app: Flask) -> APISpec:
    spec = APISpec(
        title="OpenAleph API Documentation",
        version=__version__,
        openapi_version="3.0.2",
        info=spec_info,
        externalDocs=spec_docs,
        tags=spec_tags,
        plugins=[FlaskPlugin()],
    )
    for name, spec_ in get_schemata().items():
        spec.components.schema(name, spec_)
    return spec


def build_openapi_spec(app: Flask) -> dict:
    spec = get_openapi_spec(app)
    for name, view in app.view_functions.items():
        if name in OPENAPI_EXCLUDED_VIEWS:
            continue
        log.debug(f"{name} - {view.__qualname__}")
        spec.path(view=view, app=app)
    return spec.to_dict()


def get_resolver():
    if not hasattr(SETTINGS, "_json_resolver"):
        resolver = RefResolver(URI, {})
        schemata = get_schemata()
        resolver.store[URI] = {"components": {"schemas": to_jsonschema(schemata)}}
        SETTINGS._json_resolver = resolver
    return SETTINGS._json_resolver


def get_validator(schema):
    ref = "#/components/schemas/%s" % schema
    resolver = get_resolver()
    _, schema = resolver.resolve(ref)
    return Draft4Validator(schema, format_checker=checker, resolver=resolver)
