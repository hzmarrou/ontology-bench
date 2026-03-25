"""Parse an NPLO OWL/RDF-XML ontology file using rdflib."""

from __future__ import annotations

from pathlib import Path

from rdflib import OWL, RDF, RDFS, XSD, Graph, Namespace, URIRef
from rdflib.term import Node

from .model import DatatypeProperty, ObjectProperty, OwlClass, ParsedOntology

# NPLO namespace
NPLO = Namespace("https://www.openriskmanual.org/ns/nplo.owl#")

# Meta-properties that classify data attributes (not actual domain properties)
_META_PROPERTY_NAMES = {
    "DataAttribute",
    "Confidentiality",
    "Confidential",
    "NonConfidential",
    "VariableConfidentiality",
    "Importance",
    "Critical",
    "Important",
    "Moderate",
    "Temporality",
    "Current",
    "Future",
    "Historical",
    "Variability",
    "Dynamic",
    "Static",
}


def _local_name(iri: URIRef | Node | str) -> str:
    """Extract the fragment (local name) from an IRI."""
    s = str(iri)
    if "#" in s:
        return s.rsplit("#", 1)[1]
    return s.rsplit("/", 1)[-1]


def _xsd_short(iri: URIRef | Node | str) -> str:
    """Convert full XSD IRI to short form like 'xsd:decimal'."""
    s = str(iri)
    xsd_ns = str(XSD)
    if s.startswith(xsd_ns):
        return "xsd:" + s[len(xsd_ns):]
    return s


def _is_owl_thing(iri: str | None) -> bool:
    if iri is None:
        return True
    return str(iri) == str(OWL.Thing) or "owl#Thing" in str(iri)


def parse_owl(path: Path) -> ParsedOntology:
    """Parse an OWL/RDF-XML file and return a ParsedOntology."""
    g = Graph()
    g.parse(str(path), format="xml")

    # -- Ontology metadata --
    ont_iri = None
    for s in g.subjects(RDF.type, OWL.Ontology):
        ont_iri = s
        break

    namespace = str(ont_iri) if ont_iri else ""
    title = ""
    version = ""
    if ont_iri:
        for o in g.objects(ont_iri, URIRef("http://purl.org/dc/elements/1.1/title")):
            title = str(o)
        for o in g.objects(ont_iri, OWL.versionInfo):
            version = str(o)

    # -- Classes --
    classes: list[OwlClass] = []
    for cls_iri in g.subjects(RDF.type, OWL.Class):
        name = _local_name(cls_iri)
        if not name or name.startswith("http"):
            continue

        # Find parent (rdfs:subClassOf)
        parent_iri = None
        for parent in g.objects(cls_iri, RDFS.subClassOf):
            parent_str = str(parent)
            if _is_owl_thing(parent_str):
                parent_iri = None
            else:
                parent_iri = parent_str
            break  # Take first parent

        # Comment
        comment = ""
        for c in g.objects(cls_iri, RDFS.comment):
            comment = str(c)
            break

        classes.append(OwlClass(
            iri=str(cls_iri),
            name=name,
            parent_iri=parent_iri,
            comment=comment,
        ))

    # -- Object Properties --
    object_properties: list[ObjectProperty] = []
    for prop_iri in g.subjects(RDF.type, OWL.ObjectProperty):
        name = _local_name(prop_iri)
        if not name:
            continue

        # Domain and range
        domain_iri = ""
        for d in g.objects(prop_iri, RDFS.domain):
            domain_iri = str(d)
            break
        range_iri = ""
        for r in g.objects(prop_iri, RDFS.range):
            range_iri = str(r)
            break

        # Functional?
        is_functional = (prop_iri, RDF.type, OWL.FunctionalProperty) in g

        # Inverse
        inverse_iri = None
        for inv in g.objects(prop_iri, OWL.inverseOf):
            inverse_iri = str(inv)
            break

        # Disjoint with
        disjoint_iris = []
        for disj in g.objects(prop_iri, OWL.propertyDisjointWith):
            disjoint_iris.append(str(disj))

        object_properties.append(ObjectProperty(
            iri=str(prop_iri),
            name=name,
            domain_iri=domain_iri,
            range_iri=range_iri,
            is_functional=is_functional,
            inverse_iri=inverse_iri,
            disjoint_with_iris=disjoint_iris,
        ))

    # -- Datatype Properties --
    datatype_properties: list[DatatypeProperty] = []
    for prop_iri in g.subjects(RDF.type, OWL.DatatypeProperty):
        name = _local_name(prop_iri)
        if not name:
            continue

        # Skip meta-properties (DataAttribute, Confidentiality, etc.)
        if name in _META_PROPERTY_NAMES:
            continue

        # Domain
        domain_iri = ""
        for d in g.objects(prop_iri, RDFS.domain):
            domain_iri = str(d)
            break

        # Skip properties without a domain (they're abstract/meta)
        if not domain_iri:
            continue

        # Range — can be a direct XSD type or an owl:oneOf enumeration
        range_xsd = "xsd:string"  # default
        for r in g.objects(prop_iri, RDFS.range):
            r_str = str(r)
            if str(XSD) in r_str:
                # Direct XSD type (e.g., xsd:decimal, xsd:dateTime)
                range_xsd = _xsd_short(r)
            # else: OWL enumeration (oneOf) → treat as string
            break

        # Comment — take the first non-EBA comment, or any comment
        comment = ""
        eba_ref = ""
        for c in g.objects(prop_iri, RDFS.comment):
            c_str = str(c)
            if c_str.startswith("EBA"):
                eba_ref = c_str
            elif not comment:
                comment = c_str
        if not comment and eba_ref:
            comment = eba_ref

        datatype_properties.append(DatatypeProperty(
            iri=str(prop_iri),
            name=name,
            domain_iri=domain_iri,
            range_xsd=range_xsd,
            comment=comment,
        ))

    return ParsedOntology(
        namespace=namespace,
        title=title,
        version=version,
        classes=sorted(classes, key=lambda c: c.name),
        object_properties=sorted(object_properties, key=lambda p: p.name),
        datatype_properties=sorted(datatype_properties, key=lambda p: p.name),
    )
