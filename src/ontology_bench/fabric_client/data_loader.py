"""Load CSV data into Fabric Lakehouse tables via Livy Spark SQL."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from .livy_api import LivyClient

# The 14 NPLO tables in dependency order (parents before children)
NPLO_TABLES = [
    "counterparty_group",
    "borrower",
    "loan",
    "loan_borrower_link",
    "collection_agent",
    "insurance_provider",
    "insolvency_practitioner",
    "receiver",
    "rating_agency",
    "collateral",
    "property_collateral",
    "forbearance_event",
    "enforcement_event",
    "external_collection_event",
]

# Postgres DDL type → Spark SQL type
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

DEFAULT_BATCH_SIZE = 500
DEFAULT_SCHEMA = "dbo"


def parse_ddl(ddl_path: Path) -> dict[str, list[tuple[str, str]]]:
    """Parse DDL to extract {table_name: [(column_name, spark_type), ...]}."""
    text = ddl_path.read_text(encoding="utf-8")
    tables: dict[str, list[tuple[str, str]]] = {}

    # Find CREATE TABLE blocks
    pattern = re.compile(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)\s*\((.*?)\);",
        re.DOTALL | re.IGNORECASE,
    )

    for match in pattern.finditer(text):
        table_name = match.group(1).lower()
        body = match.group(2)
        columns: list[tuple[str, str]] = []

        for line in body.split("\n"):
            line = line.strip().rstrip(",")
            if not line:
                continue

            # Skip constraints (CHECK, PRIMARY KEY, UNIQUE, REFERENCES-only lines)
            upper = line.upper()
            if any(upper.startswith(kw) for kw in ("CHECK", "PRIMARY KEY", "UNIQUE", "CONSTRAINT")):
                continue

            # Parse column definition: column_name TYPE [modifiers...]
            parts = line.split()
            if len(parts) < 2:
                continue

            col_name = parts[0].lower()
            # Skip if it looks like a keyword, not a column name
            if col_name.upper() in ("CHECK", "PRIMARY", "UNIQUE", "CONSTRAINT", "CREATE", "INDEX"):
                continue

            col_type_raw = parts[1].upper()
            # Strip parenthesized precision: NUMERIC(18,2) → NUMERIC, CHAR(2) → CHAR
            col_type_base = re.sub(r"\(.*\)", "", col_type_raw)

            spark_type = _PG_TO_SPARK.get(col_type_base, "STRING")
            columns.append((col_name, spark_type))

        if columns:
            tables[table_name] = columns

    return tables


def _qualified(table_name: str, schema: str = DEFAULT_SCHEMA) -> str:
    """Return schema-qualified table name (e.g., dbo.borrower)."""
    return f"{schema}.{table_name}"


def create_table(
    livy: LivyClient, table_name: str, columns: list[tuple[str, str]], schema: str = DEFAULT_SCHEMA
) -> None:
    """Create a Delta table in the Lakehouse."""
    fqn = _qualified(table_name, schema)
    col_defs = ", ".join(f"{name} {stype}" for name, stype in columns)
    sql = f"CREATE TABLE IF NOT EXISTS {fqn} ({col_defs}) USING DELTA"
    print(f"  Creating table: {fqn} ({len(columns)} columns)")
    livy.sql(sql)


def load_csv(
    livy: LivyClient,
    table_name: str,
    csv_path: Path,
    columns: list[tuple[str, str]],
    batch_size: int = DEFAULT_BATCH_SIZE,
    schema: str = DEFAULT_SCHEMA,
) -> int:
    """Load CSV data into a table using batched INSERT statements. Returns row count."""
    fqn = _qualified(table_name, schema)

    with open(csv_path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        print(f"  {fqn}: 0 rows (empty CSV)")
        return 0

    col_names = [name for name, _ in columns]
    col_types = {name: stype for name, stype in columns}
    col_list = ", ".join(col_names)

    total = len(rows)
    loaded = 0

    for batch_start in range(0, total, batch_size):
        batch = rows[batch_start:batch_start + batch_size]
        value_rows = []

        for row in batch:
            vals = []
            for col in col_names:
                raw = row.get(col, "")
                vals.append(_format_value(raw, col_types[col]))
            value_rows.append(f"({', '.join(vals)})")

        sql = f"INSERT INTO {fqn} ({col_list}) VALUES {', '.join(value_rows)}"
        livy.sql(sql)
        loaded += len(batch)

        if total > batch_size:
            pct = int(loaded / total * 100)
            print(f"  {fqn}: {loaded}/{total} rows ({pct}%)", end="\r")

    print(f"  {fqn}: {total} rows loaded" + " " * 20)
    return total


def _format_value(raw: str, spark_type: str) -> str:
    """Format a CSV value for Spark SQL INSERT."""
    if raw == "" or raw is None:
        return "NULL"

    if spark_type in ("BIGINT", "INT", "DOUBLE"):
        return raw

    if spark_type == "BOOLEAN":
        return raw.lower()

    if spark_type == "DATE":
        return f"DATE '{raw}'"

    if spark_type == "TIMESTAMP":
        # Strip timezone offset for Spark compatibility
        clean = re.sub(r"[+-]\d{2}:\d{2}$", "", raw)
        return f"TIMESTAMP '{clean}'"

    # STRING — escape single quotes
    escaped = raw.replace("'", "''")
    return f"'{escaped}'"


def drop_table(livy: LivyClient, table_name: str, schema: str = DEFAULT_SCHEMA) -> None:
    """Drop a table if it exists."""
    fqn = _qualified(table_name, schema)
    livy.sql(f"DROP TABLE IF EXISTS {fqn}")


def load_all_nplo(
    livy: LivyClient,
    data_dir: Path,
    ddl_path: Path,
    batch_size: int = DEFAULT_BATCH_SIZE,
    db_schema: str = DEFAULT_SCHEMA,
) -> dict[str, int]:
    """Load all 14 NPLO tables. Returns {table_name: row_count}."""
    table_defs = parse_ddl(ddl_path)
    results: dict[str, int] = {}

    for table_name in NPLO_TABLES:
        csv_path = data_dir / f"{table_name}.csv"
        if not csv_path.exists():
            print(f"  WARNING: {csv_path} not found, skipping")
            continue

        columns = table_defs.get(table_name)
        if not columns:
            print(f"  WARNING: {table_name} not found in DDL, skipping")
            continue

        create_table(livy, table_name, columns, schema=db_schema)
        count = load_csv(livy, table_name, csv_path, columns, batch_size, schema=db_schema)
        results[table_name] = count

    return results


def save_manifest(results: dict[str, int], out_path: Path) -> None:
    """Save load results to a manifest JSON file."""
    import datetime
    manifest = {
        "loaded_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "tables": len(results),
        "total_rows": sum(results.values()),
        "row_counts": results,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
