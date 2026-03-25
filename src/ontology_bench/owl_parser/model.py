"""Dataclasses representing a parsed OWL ontology."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class OwlClass:
    """An OWL class (entity type)."""

    iri: str
    name: str
    parent_iri: str | None = None
    comment: str = ""

    @property
    def parent_name(self) -> str | None:
        if self.parent_iri and "#" in self.parent_iri:
            return self.parent_iri.rsplit("#", 1)[1]
        return None


@dataclass
class ObjectProperty:
    """An OWL object property (relationship between classes)."""

    iri: str
    name: str
    domain_iri: str
    range_iri: str
    is_functional: bool = False
    inverse_iri: str | None = None
    disjoint_with_iris: list[str] = field(default_factory=list)

    @property
    def domain_name(self) -> str:
        return self.domain_iri.rsplit("#", 1)[1] if "#" in self.domain_iri else self.domain_iri

    @property
    def range_name(self) -> str:
        return self.range_iri.rsplit("#", 1)[1] if "#" in self.range_iri else self.range_iri

    @property
    def inverse_name(self) -> str | None:
        if self.inverse_iri and "#" in self.inverse_iri:
            return self.inverse_iri.rsplit("#", 1)[1]
        return None


@dataclass
class DatatypeProperty:
    """An OWL datatype property (attribute of a class)."""

    iri: str
    name: str
    domain_iri: str
    range_xsd: str = "xsd:string"
    comment: str = ""

    @property
    def domain_name(self) -> str:
        return self.domain_iri.rsplit("#", 1)[1] if "#" in self.domain_iri else self.domain_iri

    @property
    def fabric_value_type(self) -> str:
        """Map XSD type to Fabric ontology valueType."""
        mapping = {
            "xsd:decimal": "Double",
            "xsd:float": "Double",
            "xsd:double": "Double",
            "xsd:integer": "BigInt",
            "xsd:int": "BigInt",
            "xsd:long": "BigInt",
            "xsd:nonNegativeInteger": "BigInt",
            "xsd:positiveInteger": "BigInt",
            "xsd:dateTime": "DateTime",
            "xsd:date": "DateTime",
            "xsd:boolean": "Boolean",
            "xsd:string": "String",
            "xsd:anyURI": "String",
        }
        return mapping.get(self.range_xsd, "String")


@dataclass
class ParsedOntology:
    """Complete parsed OWL ontology."""

    namespace: str
    title: str
    version: str
    classes: list[OwlClass] = field(default_factory=list)
    object_properties: list[ObjectProperty] = field(default_factory=list)
    datatype_properties: list[DatatypeProperty] = field(default_factory=list)

    def class_by_name(self, name: str) -> OwlClass | None:
        return next((c for c in self.classes if c.name == name), None)

    def object_property_by_name(self, name: str) -> ObjectProperty | None:
        return next((p for p in self.object_properties if p.name == name), None)

    def datatype_properties_for_class(self, class_name: str) -> list[DatatypeProperty]:
        """Return all datatype properties whose domain is the given class."""
        return [
            p for p in self.datatype_properties
            if p.domain_name == class_name
        ]

    def subclasses_of(self, class_name: str) -> list[OwlClass]:
        """Return direct subclasses of the given class."""
        return [c for c in self.classes if c.parent_name == class_name]

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @property
    def summary(self) -> str:
        lines = [
            f"Ontology: {self.title} (v{self.version})",
            f"Namespace: {self.namespace}",
            f"Classes: {len(self.classes)}",
            f"Object Properties: {len(self.object_properties)}",
            f"Datatype Properties: {len(self.datatype_properties)}",
            "",
            "Class hierarchy:",
        ]
        roots = [c for c in self.classes if c.parent_iri is None or "owl#Thing" in (c.parent_iri or "")]
        for root in sorted(roots, key=lambda c: c.name):
            lines.append(f"  {root.name}")
            for child in sorted(self.subclasses_of(root.name), key=lambda c: c.name):
                lines.append(f"    {child.name}")
                for grandchild in sorted(self.subclasses_of(child.name), key=lambda c: c.name):
                    lines.append(f"      {grandchild.name}")

        lines.append("")
        lines.append("Object properties:")
        for p in sorted(self.object_properties, key=lambda p: p.name):
            inv = f" (inverse: {p.inverse_name})" if p.inverse_name else ""
            func = " [functional]" if p.is_functional else ""
            lines.append(f"  {p.domain_name} --{p.name}--> {p.range_name}{func}{inv}")

        lines.append("")
        lines.append("Datatype properties per class:")
        for cls in sorted(self.classes, key=lambda c: c.name):
            props = self.datatype_properties_for_class(cls.name)
            if props:
                lines.append(f"  {cls.name}: {len(props)} properties")

        return "\n".join(lines)
