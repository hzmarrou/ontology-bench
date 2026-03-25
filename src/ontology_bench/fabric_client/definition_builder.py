"""Build and manipulate Fabric ontology definitions (base64-encoded parts)."""

from __future__ import annotations

import base64
import json
import random
import uuid


# ---------------------------------------------------------------------------
# ID generation
# ---------------------------------------------------------------------------

def generate_id() -> str:
    """Generate a positive 64-bit integer as string (entity/property/relationship IDs)."""
    return str(random.randint(10**15, 10**18))


def generate_guid() -> str:
    """Generate a UUID4 string (binding/contextualization IDs)."""
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# Encode / decode definitions
# ---------------------------------------------------------------------------

def decode_definition(raw: dict) -> list[dict]:
    """Decode a Fabric API definition response into a list of {path, content} dicts."""
    parts = []
    for part in raw.get("definition", {}).get("parts", []):
        path = part.get("path", "")
        payload = part.get("payload", "")
        try:
            content = json.loads(base64.b64decode(payload))
        except (json.JSONDecodeError, Exception):
            content = base64.b64decode(payload).decode("utf-8", errors="replace")
        parts.append({"path": path, "content": content})
    return parts


def encode_definition(parts: list[dict]) -> dict:
    """Encode a list of {path, content} dicts into Fabric API format."""
    encoded_parts = []
    for part in parts:
        content = part["content"]
        if isinstance(content, dict):
            payload_bytes = json.dumps(content).encode("utf-8")
        else:
            payload_bytes = str(content).encode("utf-8")
        encoded_parts.append({
            "path": part["path"],
            "payload": base64.b64encode(payload_bytes).decode("ascii"),
            "payloadType": "InlineBase64",
        })
    return {"parts": encoded_parts}


# ---------------------------------------------------------------------------
# Properties
# ---------------------------------------------------------------------------

def make_property(name: str, value_type: str, prop_id: str | None = None) -> dict:
    """Create a property definition."""
    return {
        "id": prop_id or generate_id(),
        "name": name,
        "redefines": None,
        "baseTypeNamespaceType": None,
        "valueType": value_type,
    }


# ---------------------------------------------------------------------------
# Entity types
# ---------------------------------------------------------------------------

def make_entity_type(
    name: str,
    properties: list[dict] | None = None,
    entity_id: str | None = None,
    entity_id_parts: list[str] | None = None,
    display_name_property_id: str | None = None,
) -> tuple[str, dict]:
    """Create an entity type definition. Returns (entity_id, definition)."""
    et_id = entity_id or generate_id()
    props = properties or []

    # Default: first property is the key
    key_ids = entity_id_parts or ([props[0]["id"]] if props else [])
    display_id = display_name_property_id or (key_ids[0] if key_ids else None)

    definition = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/ontology/entityType/1.0.0/schema.json",
        "id": et_id,
        "namespace": "usertypes",
        "baseEntityTypeId": None,
        "name": name,
        "entityIdParts": key_ids,
        "displayNamePropertyId": display_id,
        "namespaceType": "Custom",
        "visibility": "Visible",
        "properties": props,
        "timeseriesProperties": [],
    }
    return et_id, definition


def add_entity_type(parts: list[dict], et_id: str, definition: dict) -> list[dict]:
    path = f"EntityTypes/{et_id}/definition.json"
    parts.append({"path": path, "content": definition})
    return parts


def get_entity_type(parts: list[dict], et_id: str) -> dict | None:
    path = f"EntityTypes/{et_id}/definition.json"
    for p in parts:
        if p["path"] == path:
            return p["content"]
    return None


def remove_entity_type(parts: list[dict], et_id: str) -> list[dict]:
    prefix = f"EntityTypes/{et_id}/"
    return [p for p in parts if not p["path"].startswith(prefix)]


def list_entity_types(parts: list[dict]) -> list[dict]:
    return [
        p["content"] for p in parts
        if p["path"].startswith("EntityTypes/") and p["path"].endswith("/definition.json")
        and p["path"].count("/") == 2
    ]


# ---------------------------------------------------------------------------
# Relationship types
# ---------------------------------------------------------------------------

def make_relationship_type(
    name: str,
    source_entity_type_id: str,
    target_entity_type_id: str,
    relationship_id: str | None = None,
) -> tuple[str, dict]:
    """Create a relationship type definition. Returns (rel_id, definition)."""
    rt_id = relationship_id or generate_id()
    definition = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/ontology/relationshipType/1.0.0/schema.json",
        "namespace": "usertypes",
        "id": rt_id,
        "name": name,
        "namespaceType": "Custom",
        "source": {"entityTypeId": source_entity_type_id},
        "target": {"entityTypeId": target_entity_type_id},
    }
    return rt_id, definition


def add_relationship_type(parts: list[dict], rt_id: str, definition: dict) -> list[dict]:
    path = f"RelationshipTypes/{rt_id}/definition.json"
    parts.append({"path": path, "content": definition})
    return parts


def list_relationship_types(parts: list[dict]) -> list[dict]:
    return [
        p["content"] for p in parts
        if p["path"].startswith("RelationshipTypes/") and p["path"].endswith("/definition.json")
        and p["path"].count("/") == 2
    ]


# ---------------------------------------------------------------------------
# Data bindings (entity → lakehouse table)
# ---------------------------------------------------------------------------

def make_property_binding(source_column: str, target_property_id: str) -> dict:
    return {"sourceColumnName": source_column, "targetPropertyId": target_property_id}


def make_lakehouse_binding(
    entity_type_id: str,
    property_bindings: list[dict],
    workspace_id: str,
    lakehouse_id: str,
    table_name: str,
    binding_type: str = "NonTimeSeries",
    timestamp_column: str | None = None,
    source_schema: str = "dbo",
    binding_id: str | None = None,
) -> tuple[str, dict]:
    """Create a lakehouse data binding. Returns (binding_id, definition)."""
    bid = binding_id or generate_guid()
    definition: dict = {
        "id": bid,
        "dataBindingConfiguration": {
            "dataBindingType": binding_type,
            "propertyBindings": property_bindings,
            "sourceTableProperties": {
                "sourceType": "LakehouseTable",
                "workspaceId": workspace_id,
                "itemId": lakehouse_id,
                "sourceTableName": table_name,
                "sourceSchema": source_schema,
            },
        },
    }
    if binding_type == "TimeSeries" and timestamp_column:
        definition["dataBindingConfiguration"]["timestampColumnName"] = timestamp_column
    return bid, definition


def add_data_binding(
    parts: list[dict], entity_type_id: str, binding_id: str, definition: dict
) -> list[dict]:
    path = f"EntityTypes/{entity_type_id}/DataBindings/{binding_id}.json"
    parts.append({"path": path, "content": definition})
    return parts


def list_data_bindings(parts: list[dict], entity_type_id: str | None = None) -> list[dict]:
    results = []
    for p in parts:
        if "/DataBindings/" in p["path"] and p["path"].endswith(".json"):
            if entity_type_id is None or p["path"].startswith(f"EntityTypes/{entity_type_id}/"):
                results.append(p["content"])
    return results


# ---------------------------------------------------------------------------
# Contextualizations (relationship → junction/FK table)
# ---------------------------------------------------------------------------

def make_key_ref_binding(source_column: str, target_property_id: str) -> dict:
    return {"sourceColumnName": source_column, "targetPropertyId": target_property_id}


def make_contextualization(
    workspace_id: str,
    lakehouse_id: str,
    table_name: str,
    source_key_bindings: list[dict],
    target_key_bindings: list[dict],
    source_schema: str = "dbo",
    ctx_id: str | None = None,
) -> tuple[str, dict]:
    """Create a relationship contextualization. Returns (ctx_id, definition)."""
    cid = ctx_id or generate_guid()
    definition = {
        "id": cid,
        "dataBindingTable": {
            "workspaceId": workspace_id,
            "itemId": lakehouse_id,
            "sourceTableName": table_name,
            "sourceSchema": source_schema,
            "sourceType": "LakehouseTable",
        },
        "sourceKeyRefBindings": source_key_bindings,
        "targetKeyRefBindings": target_key_bindings,
    }
    return cid, definition


def add_contextualization(
    parts: list[dict], rt_id: str, ctx_id: str, definition: dict
) -> list[dict]:
    path = f"RelationshipTypes/{rt_id}/Contextualizations/{ctx_id}.json"
    parts.append({"path": path, "content": definition})
    return parts


def list_contextualizations(parts: list[dict], rt_id: str | None = None) -> list[dict]:
    results = []
    for p in parts:
        if "/Contextualizations/" in p["path"] and p["path"].endswith(".json"):
            if rt_id is None or p["path"].startswith(f"RelationshipTypes/{rt_id}/"):
                results.append(p["content"])
    return results


# ---------------------------------------------------------------------------
# Initial empty definition
# ---------------------------------------------------------------------------

def empty_definition() -> list[dict]:
    """Return a minimal definition with just the root definition.json."""
    return [{"path": "definition.json", "content": {}}]
