"""Generate full NPLO RDF for Ontology Playground catalogue."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ontology_bench.owl_parser.parser import parse_owl

NS = "https://www.openriskmanual.org/ns/nplo/"

ENTITY_STYLE = {
    "Borrower": ("\U0001f464", "#0078D4"),
    "IndividualBorrower": ("\U0001f9d1", "#0078D4"),
    "CorporateBorrower": ("\U0001f3e2", "#0063B1"),
    "Counterparty": ("\U0001f465", "#2B579A"),
    "Loan": ("\U0001f4c4", "#D13438"),
    "PersonalLoan": ("\U0001f3e0", "#E74856"),
    "CorporateLoan": ("\U0001f3ed", "#C50F1F"),
    "LoanBorrowerLink": ("\U0001f517", "#5C2D91"),
    "CounterpartyGroup": ("\U0001f3e2", "#107C10"),
    "Collateral": ("\U0001f48e", "#FFB900"),
    "PropertyCollateral": ("\U0001f3d7", "#CA5010"),
    "Forbearance": ("\U0001f91d", "#008272"),
    "Enforcement": ("\u2696", "#8764B8"),
    "ExternalCollection": ("\U0001f4de", "#E3008C"),
    "CollectionAgent": ("\U0001f575", "#4A154B"),
    "InsuranceProvider": ("\U0001f6e1", "#0063B1"),
    "InsolvencyPractitioner": ("\U0001f4cb", "#7A7574"),
    "Receiver": ("\U0001f528", "#486860"),
    "RatingAgency": ("\u2b50", "#C19C00"),
}

XSD_TO_TYPE = {
    "xsd:decimal": "decimal",
    "xsd:float": "decimal",
    "xsd:double": "decimal",
    "xsd:integer": "integer",
    "xsd:int": "integer",
    "xsd:long": "integer",
    "xsd:nonNegativeInteger": "integer",
    "xsd:positiveInteger": "integer",
    "xsd:dateTime": "datetime",
    "xsd:date": "date",
    "xsd:boolean": "boolean",
    "xsd:string": "string",
    "xsd:anyURI": "string",
}

EXTRA_RELS = [
    ("collateral_has_insurance_provider", "Collateral", "InsuranceProvider", "many-to-one"),
    ("enforcement_has_insolvency_practitioner", "Enforcement", "InsolvencyPractitioner", "many-to-one"),
    ("enforcement_has_receiver", "Enforcement", "Receiver", "many-to-one"),
    ("property_collateral_is_subtype_of", "PropertyCollateral", "Collateral", "one-to-one"),
    ("borrower_rated_by", "Borrower", "RatingAgency", "many-to-one"),
]


def _esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def generate(owl_path, out_path):
    owl = parse_owl(owl_path)

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append("<rdf:RDF")
    lines.append('    xml:base="' + NS + '"')
    lines.append('    xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"')
    lines.append('    xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"')
    lines.append('    xmlns:owl="http://www.w3.org/2002/07/owl#"')
    lines.append('    xmlns:xsd="http://www.w3.org/2001/XMLSchema#"')
    lines.append('    xmlns:ont="' + NS + '">')
    lines.append("")
    lines.append('    <owl:Ontology rdf:about="' + NS + '">')
    lines.append("        <rdfs:label>NPLO Credit Risk</rdfs:label>")
    lines.append("        <rdfs:comment>Non-Performing Loan Ontology (NPLO) v0.1 aligned with European Banking Authority NPL Data Templates. Full ontology: 18 OWL classes with hierarchy, 16 object properties, 338 datatype properties with EBA field references. Plus 5 FK-based relationships and LoanBorrowerLink junction entity for Fabric integration.</rdfs:comment>")
    lines.append("    </owl:Ontology>")

    # --- Classes ---
    lines.append("")
    lines.append("    <!-- ===================== -->")
    lines.append("    <!-- Entity Types (Classes) -->")
    lines.append("    <!-- ===================== -->")

    # Skip subclass entities — they share tables and have no edges in the graph
    # Keep only root classes that map to actual Fabric entities
    skip_classes = {"IndividualBorrower", "CorporateBorrower", "PersonalLoan", "CorporateLoan", "Counterparty"}

    for cls in sorted(owl.classes, key=lambda c: c.name):
        if cls.name in skip_classes:
            continue
        icon, color = ENTITY_STYLE.get(cls.name, ("\U0001f4e6", "#666666"))
        lines.append("")
        lines.append('    <owl:Class rdf:about="' + NS + cls.name + '">')
        lines.append("        <rdfs:label>" + cls.name + "</rdfs:label>")
        lines.append("        <rdfs:comment>" + _esc(cls.comment) + "</rdfs:comment>")
        lines.append("        <ont:icon>" + icon + "</ont:icon>")
        lines.append('        <ont:color>' + color + "</ont:color>")
        lines.append("    </owl:Class>")

    # LoanBorrowerLink (not in OWL)
    icon, color = ENTITY_STYLE["LoanBorrowerLink"]
    lines.append("")
    lines.append('    <owl:Class rdf:about="' + NS + 'LoanBorrowerLink">')
    lines.append("        <rdfs:label>LoanBorrowerLink</rdfs:label>")
    lines.append("        <rdfs:comment>Junction entity linking borrowers to loans with role (primary, co-borrower, guarantor).</rdfs:comment>")
    lines.append("        <ont:icon>" + icon + "</ont:icon>")
    lines.append("        <ont:color>" + color + "</ont:color>")
    lines.append("    </owl:Class>")

    # --- Datatype Properties ---
    lines.append("")
    lines.append("    <!-- ================ -->")
    lines.append("    <!-- Data Properties   -->")
    lines.append("    <!-- ================ -->")

    # Remap Counterparty properties to Borrower (Counterparty is skipped as entity)
    domain_remap = {
        "Counterparty": "Borrower",
        "IndividualBorrower": "Borrower",
        "CorporateBorrower": "Borrower",
        "PersonalLoan": "Loan",
        "CorporateLoan": "Loan",
    }

    for prop in owl.datatype_properties:
        domain_name = prop.domain_name
        if domain_name in skip_classes:
            domain_name = domain_remap.get(domain_name, domain_name)

        ptype = XSD_TO_TYPE.get(prop.range_xsd, "string")
        prop_id = domain_name.lower() + "_" + prop.name
        xsd_local = prop.range_xsd.replace("xsd:", "")
        domain_iri = NS + domain_name

        lines.append("")
        lines.append('    <owl:DatatypeProperty rdf:about="' + NS + prop_id + '">')
        lines.append("        <rdfs:label>" + prop.name + "</rdfs:label>")
        if prop.comment:
            lines.append("        <rdfs:comment>" + _esc(prop.comment) + "</rdfs:comment>")
        lines.append('        <rdfs:domain rdf:resource="' + domain_iri + '"/>')
        lines.append('        <rdfs:range rdf:resource="http://www.w3.org/2001/XMLSchema#' + xsd_local + '"/>')
        lines.append("        <ont:propertyType>" + ptype + "</ont:propertyType>")
        lines.append("    </owl:DatatypeProperty>")

    # LoanBorrowerLink properties
    for pname, ptype, is_id in [("loan_id", "integer", True), ("borrower_id", "integer", False), ("role_type", "string", False)]:
        xsd_local = "integer" if ptype == "integer" else "string"
        lines.append("")
        lines.append('    <owl:DatatypeProperty rdf:about="' + NS + "lbl_" + pname + '">')
        lines.append("        <rdfs:label>" + pname + "</rdfs:label>")
        lines.append('        <rdfs:domain rdf:resource="' + NS + 'LoanBorrowerLink"/>')
        lines.append('        <rdfs:range rdf:resource="http://www.w3.org/2001/XMLSchema#' + xsd_local + '"/>')
        if is_id:
            lines.append('        <ont:isIdentifier rdf:datatype="http://www.w3.org/2001/XMLSchema#boolean">true</ont:isIdentifier>')
        lines.append("        <ont:propertyType>" + ptype + "</ont:propertyType>")
        lines.append("    </owl:DatatypeProperty>")

    # --- Object Properties ---
    lines.append("")
    lines.append("    <!-- ======================== -->")
    lines.append("    <!-- Object Properties         -->")
    lines.append("    <!-- ======================== -->")

    seen_rels = set()  # Deduplicate after remapping
    for prop in owl.object_properties:
        domain_name = domain_remap.get(prop.domain_name, prop.domain_name)
        range_name = domain_remap.get(prop.range_name, prop.range_name)
        from_id = domain_name.lower()
        to_id = range_name.lower()
        card = "many-to-one" if prop.is_functional else "many-to-many"

        # Skip duplicates after remapping
        rel_key = from_id + "->" + to_id + ":" + prop.name
        if rel_key in seen_rels:
            continue
        seen_rels.add(rel_key)

        lines.append("")
        lines.append('    <owl:ObjectProperty rdf:about="' + NS + prop.name + '">')
        lines.append("        <rdfs:label>" + prop.name + "</rdfs:label>")
        lines.append('        <rdfs:domain rdf:resource="' + NS + domain_name + '"/>')
        lines.append('        <rdfs:range rdf:resource="' + NS + range_name + '"/>')
        lines.append("        <ont:cardinality>" + card + "</ont:cardinality>")
        lines.append("        <ont:fromEntityId>" + from_id + "</ont:fromEntityId>")
        lines.append("        <ont:toEntityId>" + to_id + "</ont:toEntityId>")
        lines.append("    </owl:ObjectProperty>")

    # FK-based relationships
    for name, src, tgt, card in EXTRA_RELS:
        lines.append("")
        lines.append('    <owl:ObjectProperty rdf:about="' + NS + name + '">')
        lines.append("        <rdfs:label>" + name.replace("_", " ") + "</rdfs:label>")
        lines.append('        <rdfs:domain rdf:resource="' + NS + src + '"/>')
        lines.append('        <rdfs:range rdf:resource="' + NS + tgt + '"/>')
        lines.append("        <ont:cardinality>" + card + "</ont:cardinality>")
        lines.append("        <ont:fromEntityId>" + src.lower() + "</ont:fromEntityId>")
        lines.append("        <ont:toEntityId>" + tgt.lower() + "</ont:toEntityId>")
        lines.append("    </owl:ObjectProperty>")

    lines.append("")
    lines.append("</rdf:RDF>")

    rdf_text = "\n".join(lines)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rdf_text, encoding="utf-8")

    print("Written: " + str(out_path))
    print("Size: " + str(len(rdf_text)) + " bytes")
    print("Classes: " + str(len(owl.classes) + 1))
    print("Datatype properties: " + str(len(owl.datatype_properties) + 3))
    print("Object properties: " + str(len(owl.object_properties) + len(EXTRA_RELS)))


if __name__ == "__main__":
    owl_path = Path(__file__).resolve().parent.parent.parent / "ontology2data" / "mapping" / "npl-ontology" / "ontology.xml"
    out_path = Path(__file__).resolve().parent.parent.parent / "Ontology-Playground" / "catalogue" / "community" / "ontology-bench" / "nplo-credit-risk" / "nplo-credit-risk.rdf"
    generate(owl_path, out_path)
