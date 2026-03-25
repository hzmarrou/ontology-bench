"""Bridge: OWL parsed ontology + mapping CSVs -> Fabric ontology definition."""

from __future__ import annotations

import csv
from pathlib import Path

from ..fabric_client.definition_builder import (
    add_contextualization,
    add_data_binding,
    add_entity_type,
    add_relationship_type,
    empty_definition,
    encode_definition,
    make_contextualization,
    make_entity_type,
    make_key_ref_binding,
    make_lakehouse_binding,
    make_property,
    make_property_binding,
    make_relationship_type,
)
from .model import ParsedOntology
from ..fabric_client.data_loader import parse_ddl

# Postgres/Spark type -> Fabric valueType
_SPARK_TO_FABRIC = {
    "BIGINT": "BigInt",
    "INT": "BigInt",
    "DOUBLE": "Double",
    "BOOLEAN": "Boolean",
    "STRING": "String",
    "DATE": "DateTime",
    "TIMESTAMP": "DateTime",
}

# Postgres DDL type -> Spark type (reuse from data_loader)
_PG_TO_SPARK = {
    "BIGINT": "BIGINT",
    "INTEGER": "INT",
    "INT": "INT",
    "TEXT": "STRING",
    "BOOLEAN": "BOOLEAN",
    "DATE": "DATE",
    "TIMESTAMPTZ": "TIMESTAMP",
    "TIMESTAMP": "TIMESTAMP",
    "CHAR": "STRING",
    "VARCHAR": "STRING",
    "NUMERIC": "DOUBLE",
    "DECIMAL": "DOUBLE",
    "FLOAT": "DOUBLE",
    "DOUBLE": "DOUBLE",
}


def _read_class_bindings(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if "nplo.owl#" in r["nplo_class_iri"]]


def _read_property_bindings(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if "nplo.owl#" in r["nplo_property_iri"]]


def _spark_type_to_fabric(spark_type: str) -> str:
    return _SPARK_TO_FABRIC.get(spark_type, "String")


def build_fabric_ontology(
    parsed: ParsedOntology,
    mappings_dir: Path,
    ddl_path: Path,
    workspace_id: str,
    lakehouse_id: str,
    db_schema: str = "dbo",
) -> tuple[dict, dict]:
    """
    Build a complete Fabric ontology definition from OWL + mappings.

    Returns:
        (encoded_definition, metadata)

    metadata contains:
        entity_map: {table_name: {id, key_prop_id, prop_ids}}
        relationship_map: {owl_prop_name: {id, source_table, target_table}}
    """
    class_bindings = _read_class_bindings(mappings_dir / "ontology_class_bindings.csv")
    prop_bindings = _read_property_bindings(mappings_dir / "ontology_property_bindings.csv")
    table_schemas = parse_ddl(ddl_path)

    # --- Step 1: Determine which tables map to OWL classes ---
    # Flatten subclasses: use one entity per table, not per OWL class
    # e.g., borrower table -> Borrower entity (IndividualBorrower/CorporateBorrower are subtypes)
    table_to_class: dict[str, str] = {}
    for b in class_bindings:
        table = b["table_name"]
        cls_name = b["nplo_class_iri"].split("#")[1]
        # Prefer the base class (shortest name / no parent in mapping)
        # Skip subtypes — they share the same table
        owl_cls = parsed.class_by_name(cls_name)
        if owl_cls and owl_cls.parent_iri is not None:
            # This is a subclass — check if parent is already mapped to same table
            parent_mapped = any(
                bb["table_name"] == table and bb["nplo_class_iri"].split("#")[1] == owl_cls.parent_name
                for bb in class_bindings
            )
            if parent_mapped:
                continue  # Skip subclass, parent covers this table
        if table not in table_to_class:
            table_to_class[table] = cls_name

    # Special case: Counterparty maps to borrower table, but Borrower also does
    # Keep Borrower (more specific), remove Counterparty
    if table_to_class.get("borrower") == "Counterparty":
        table_to_class["borrower"] = "Borrower"

    # Junction table: loan_borrower_link is not an OWL class but is needed for
    # has_borrowed_loan / has_borrower relationships. Add it as an entity.
    if "loan_borrower_link" not in table_to_class and "loan_borrower_link" in table_schemas:
        table_to_class["loan_borrower_link"] = "LoanBorrowerLink"

    print("  Entity mapping (table -> OWL class):")
    for table, cls in sorted(table_to_class.items()):
        print("    " + table + " -> " + cls)

    # Extra columns added to tables at runtime (not in DDL)
    _extra_columns: dict[str, list[tuple[str, str]]] = {
        "borrower": [("rating_agency_id", "BIGINT")],
    }

    # --- Step 2: Build entity types with properties ---
    parts = empty_definition()
    entity_map: dict[str, dict] = {}  # table_name -> {id, key_prop_id, prop_ids, class_name}

    for table_name, class_name in sorted(table_to_class.items()):
        columns = list(table_schemas.get(table_name, []))
        # Append any extra columns
        for extra_col, extra_type in _extra_columns.get(table_name, []):
            if not any(c[0] == extra_col for c in columns):
                columns.append((extra_col, extra_type))
        if not columns:
            print("    WARNING: no DDL schema for " + table_name)
            continue

        # Build properties from DDL columns
        props = []
        prop_ids: dict[str, str] = {}  # col_name -> prop_id
        key_prop_id = None

        for col_name, spark_type in columns:
            fabric_type = _spark_type_to_fabric(spark_type)
            prop = make_property(col_name, fabric_type)
            props.append(prop)
            prop_ids[col_name] = prop["id"]

            # First column is typically the PK
            if key_prop_id is None:
                key_prop_id = prop["id"]

        et_id, et_def = make_entity_type(
            name=class_name,
            properties=props,
            entity_id_parts=[key_prop_id] if key_prop_id else [],
            display_name_property_id=key_prop_id,
        )
        parts = add_entity_type(parts, et_id, et_def)

        entity_map[table_name] = {
            "id": et_id,
            "class_name": class_name,
            "key_prop_id": key_prop_id,
            "key_col": columns[0][0] if columns else "",
            "prop_ids": prop_ids,
            "table_name": table_name,
        }

    print("  Created " + str(len(entity_map)) + " entity types")

    # --- Step 3: Build relationship types from object property bindings ---
    # Filter to relationships where both source and target tables are in our entity map
    obj_bindings = [b for b in prop_bindings if b["binding_type"] == "object"]

    # Deduplicate: some OWL properties share the same FK column (e.g., _has_type_of_identifier)
    # We need one Fabric relationship per unique OWL object property
    relationship_map: dict[str, dict] = {}  # owl_prop_name -> {id, ...}

    for b in obj_bindings:
        owl_name = b["nplo_property_iri"].split("#")[1]
        source_table = b["table_name"]
        target_table = b["target_table"]
        fk_column = b["column_name"]

        # Determine which table holds the FK (context entity for Fabric)
        # For many_to_one: the source table has the FK
        # For one_to_many (inverse): the target table has the FK
        if b["cardinality"] == "one_to_many":
            # This is an inverse relationship (e.g., group_includes_borrower)
            # The FK is on the target side (borrower.group_id)
            # Skip — Fabric doesn't need both directions; we'll handle via the forward direction
            continue

        # Both tables must be in our entity map
        if source_table not in entity_map or target_table not in entity_map:
            print("    SKIP relationship " + owl_name + ": missing table mapping")
            continue

        source_entity = entity_map[source_table]
        target_entity = entity_map[target_table]

        rt_id, rt_def = make_relationship_type(
            name=owl_name,
            source_entity_type_id=source_entity["id"],
            target_entity_type_id=target_entity["id"],
        )
        parts = add_relationship_type(parts, rt_id, rt_def)

        relationship_map[owl_name] = {
            "id": rt_id,
            "source_table": source_table,
            "target_table": target_table,
            "fk_column": fk_column,
            "context_table": source_table,  # Table that holds the FK
        }

    # --- Step 3b: Add FK-based relationships not in the OWL ontology ---
    # These exist in the DDL but NPLO v0.1 doesn't define them as object properties
    _extra_relationships = [
        ("collateral_has_insurance_provider", "collateral", "insurance_provider", "insurance_provider_id"),
        ("enforcement_has_insolvency_practitioner", "enforcement_event", "insolvency_practitioner", "insolvency_practitioner_id"),
        ("enforcement_has_receiver", "enforcement_event", "receiver", "receiver_id"),
        ("property_collateral_is_subtype_of", "property_collateral", "collateral", "collateral_id"),
        ("borrower_rated_by", "borrower", "rating_agency", "rating_agency_id"),
    ]

    for rel_name, src_table, tgt_table, fk_col in _extra_relationships:
        if src_table not in entity_map or tgt_table not in entity_map:
            continue
        source_entity = entity_map[src_table]
        target_entity = entity_map[tgt_table]

        rt_id, rt_def = make_relationship_type(
            name=rel_name,
            source_entity_type_id=source_entity["id"],
            target_entity_type_id=target_entity["id"],
        )
        parts = add_relationship_type(parts, rt_id, rt_def)

        relationship_map[rel_name] = {
            "id": rt_id,
            "source_table": src_table,
            "target_table": tgt_table,
            "fk_column": fk_col,
            "context_table": src_table,
        }

    print("  Created " + str(len(relationship_map)) + " relationship types (incl. " + str(len(_extra_relationships)) + " FK-based)")

    # --- Step 4: Add data bindings (entity -> lakehouse table) ---
    for table_name, ent in entity_map.items():
        prop_bindings_list = [
            make_property_binding(col_name, prop_id)
            for col_name, prop_id in ent["prop_ids"].items()
        ]

        bid, binding_def = make_lakehouse_binding(
            entity_type_id=ent["id"],
            property_bindings=prop_bindings_list,
            workspace_id=workspace_id,
            lakehouse_id=lakehouse_id,
            table_name=table_name,
            source_schema=db_schema,
        )
        parts = add_data_binding(parts, ent["id"], bid, binding_def)

    print("  Added " + str(len(entity_map)) + " data bindings")

    # --- Step 5: Add contextualizations (relationship -> FK column) ---
    for owl_name, rel in relationship_map.items():
        ctx_table = rel["context_table"]
        source_table = rel["source_table"]
        target_table = rel["target_table"]
        fk_column = rel["fk_column"]

        source_ent = entity_map[source_table]
        target_ent = entity_map[target_table]

        # Source key: the PK of the source entity, found in the context table
        # Target key: the FK column in the context table points to the target PK
        source_key_col = source_ent["key_col"]
        target_key_col = fk_column

        source_key_bindings = [
            make_key_ref_binding(source_key_col, source_ent["key_prop_id"])
        ]
        target_key_bindings = [
            make_key_ref_binding(target_key_col, target_ent["key_prop_id"])
        ]

        ctx_id, ctx_def = make_contextualization(
            workspace_id=workspace_id,
            lakehouse_id=lakehouse_id,
            table_name=ctx_table,
            source_key_bindings=source_key_bindings,
            target_key_bindings=target_key_bindings,
            source_schema=db_schema,
        )
        parts = add_contextualization(parts, rel["id"], ctx_id, ctx_def)

    print("  Added " + str(len(relationship_map)) + " contextualizations")

    # --- Encode ---
    encoded = encode_definition(parts)

    metadata = {
        "entity_map": entity_map,
        "relationship_map": relationship_map,
        "table_to_class": table_to_class,
    }

    return encoded, metadata
