"""Tests for the OWL parser against the NPLO ontology."""

from pathlib import Path

import pytest

from ontology_bench.owl_parser.parser import parse_owl

OWL_PATH = Path(__file__).resolve().parent.parent.parent / "ontology2data" / "mapping" / "npl-ontology" / "ontology.xml"


@pytest.fixture(scope="module")
def ontology():
    assert OWL_PATH.exists(), f"OWL file not found at {OWL_PATH}"
    return parse_owl(OWL_PATH)


# --- Class counts ---

def test_class_count(ontology):
    assert len(ontology.classes) == 18


def test_class_names(ontology):
    names = {c.name for c in ontology.classes}
    expected = {
        "Borrower", "CorporateBorrower", "IndividualBorrower",
        "Counterparty", "CounterpartyGroup",
        "Loan", "CorporateLoan", "PersonalLoan",
        "Collateral", "PropertyCollateral",
        "Enforcement", "ExternalCollection", "Forbearance",
        "CollectionAgent", "InsuranceProvider",
        "InsolvencyPractitioner", "RatingAgency", "Receiver",
    }
    assert names == expected


# --- Class hierarchy ---

def test_borrower_subclass_of_counterparty(ontology):
    borrower = ontology.class_by_name("Borrower")
    assert borrower is not None
    assert borrower.parent_name == "Counterparty"


def test_individual_borrower_subclass_of_borrower(ontology):
    ind = ontology.class_by_name("IndividualBorrower")
    assert ind is not None
    assert ind.parent_name == "Borrower"


def test_corporate_borrower_subclass_of_borrower(ontology):
    corp = ontology.class_by_name("CorporateBorrower")
    assert corp is not None
    assert corp.parent_name == "Borrower"


def test_personal_loan_subclass_of_loan(ontology):
    pl = ontology.class_by_name("PersonalLoan")
    assert pl is not None
    assert pl.parent_name == "Loan"


def test_counterparty_subclasses(ontology):
    subs = ontology.subclasses_of("Counterparty")
    sub_names = {c.name for c in subs}
    expected = {"Borrower", "CollectionAgent", "InsuranceProvider",
                "InsolvencyPractitioner", "RatingAgency", "Receiver"}
    assert sub_names == expected


def test_root_classes_have_no_parent(ontology):
    """Counterparty, Loan, Collateral, etc. should have no parent (or owl:Thing)."""
    roots = {"Counterparty", "Loan", "Collateral", "CounterpartyGroup",
             "Enforcement", "ExternalCollection", "Forbearance", "PropertyCollateral"}
    for name in roots:
        cls = ontology.class_by_name(name)
        assert cls is not None, f"Class {name} not found"
        assert cls.parent_iri is None, f"{name} should be a root class but has parent {cls.parent_iri}"


# --- Object properties ---

def test_object_property_count(ontology):
    assert len(ontology.object_properties) == 16


def test_object_property_names(ontology):
    names = {p.name for p in ontology.object_properties}
    expected = {
        "collateral_concerns_borrower", "collateral_concerns_loan",
        "collateral_has_type_of_identifier",
        "collection_concerns_borrower", "collection_concerns_loan",
        "collection_is_undertaken_by",
        "cp_is_part_of_group", "group_includes_borrower",
        "enforcement_concerns_borrower", "enforcement_concerns_loan",
        "enforcement_has_type_of_identifier",
        "forbearance_concerns_borrower", "forbearance_concerns_loan",
        "forbearance_has_type_of_identifier",
        "has_borrowed_loan", "has_borrower",
    }
    assert names == expected


def test_functional_properties(ontology):
    functional = {p.name for p in ontology.object_properties if p.is_functional}
    expected = {
        "collateral_concerns_borrower", "collateral_concerns_loan",
        "collateral_has_type_of_identifier",
        "enforcement_concerns_borrower", "enforcement_concerns_loan",
        "enforcement_has_type_of_identifier",
        "forbearance_concerns_borrower", "forbearance_concerns_loan",
        "forbearance_has_type_of_identifier",
    }
    assert functional == expected


def test_inverse_pairs(ontology):
    cp = ontology.object_property_by_name("cp_is_part_of_group")
    assert cp is not None
    assert cp.inverse_name == "group_includes_borrower"

    hbl = ontology.object_property_by_name("has_borrowed_loan")
    assert hbl is not None
    assert hbl.inverse_name == "has_borrower"


def test_domain_range(ontology):
    ccl = ontology.object_property_by_name("collateral_concerns_loan")
    assert ccl is not None
    assert ccl.domain_name == "Collateral"
    assert ccl.range_name == "Loan"

    cub = ontology.object_property_by_name("collection_is_undertaken_by")
    assert cub is not None
    assert cub.domain_name == "ExternalCollection"
    assert cub.range_name == "CollectionAgent"


# --- Datatype properties ---

def test_datatype_property_count(ontology):
    """Should have 338 domain-specific datatype properties (354 total minus 16 meta)."""
    assert len(ontology.datatype_properties) == 338


def test_no_meta_properties(ontology):
    """Meta-properties (DataAttribute, Confidential, etc.) should be excluded."""
    names = {p.name for p in ontology.datatype_properties}
    meta = {"DataAttribute", "Confidentiality", "Confidential", "NonConfidential",
            "Dynamic", "Static", "Critical", "Important", "Moderate",
            "Current", "Future", "Historical", "Temporality", "Variability",
            "Importance", "VariableConfidentiality"}
    assert names.isdisjoint(meta)


def test_all_datatype_properties_have_domain(ontology):
    for p in ontology.datatype_properties:
        assert p.domain_iri, f"Property {p.name} has no domain"


def test_loan_properties(ontology):
    loan_props = ontology.datatype_properties_for_class("Loan")
    assert len(loan_props) > 50, f"Expected >50 Loan properties, got {len(loan_props)}"
    names = {p.name for p in loan_props}
    assert "has_accrued_interest_balance_off_book" in names
    assert "has_days_in_pastdue" in names


def test_borrower_properties(ontology):
    # Borrower itself + properties with Counterparty domain
    borrower_props = ontology.datatype_properties_for_class("Borrower")
    counterparty_props = ontology.datatype_properties_for_class("Counterparty")
    total = len(borrower_props) + len(counterparty_props)
    assert total > 30, f"Expected >30 Borrower/Counterparty properties, got {total}"


def test_xsd_type_mapping(ontology):
    prop = next(
        (p for p in ontology.datatype_properties if p.name == "has_accrued_interest_balance_off_book"),
        None,
    )
    assert prop is not None
    assert prop.range_xsd == "xsd:decimal"
    assert prop.fabric_value_type == "Double"


def test_enum_properties_default_to_string(ontology):
    """Properties with owl:oneOf ranges should default to xsd:string → String."""
    prop = next(
        (p for p in ontology.datatype_properties if p.name == "has_accounting_stages_of_asset_quality"),
        None,
    )
    assert prop is not None
    assert prop.range_xsd == "xsd:string"
    assert prop.fabric_value_type == "String"


# --- Summary output ---

def test_summary_not_empty(ontology):
    summary = ontology.summary
    assert "Classes: 18" in summary
    assert "Object Properties: 16" in summary


# --- JSON round-trip ---

def test_to_dict(ontology):
    d = ontology.to_dict()
    assert len(d["classes"]) == 18
    assert len(d["object_properties"]) == 16
    assert "namespace" in d
