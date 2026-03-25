# ============================================================
# Fabric Notebook: Load NPLO Data into Lakehouse
# ============================================================
# Copy each cell below into a Fabric Notebook attached to NPLLakehouse.
# Run cells in order.
#
# Prerequisites:
#   - Upload the CSV files from ontology2data/data_medium/ to the Lakehouse Files section
#   - Path: Files/nplo_csv/  (create this folder and upload the 14 CSVs there)
#
# The 14 NPLO CSV files to upload:
#   counterparty_group.csv, borrower.csv, loan.csv, loan_borrower_link.csv,
#   collateral.csv, property_collateral.csv, forbearance_event.csv,
#   enforcement_event.csv, external_collection_event.csv, collection_agent.csv,
#   insurance_provider.csv, insolvency_practitioner.csv, receiver.csv,
#   rating_agency.csv
# ============================================================

# ---- CELL 1: Define schemas ----

from pyspark.sql.types import *

# Schema definitions matching ontology2data DDL
schemas = {
    "counterparty_group": StructType([
        StructField("counterparty_group_id", LongType()),
        StructField("group_name", StringType()),
        StructField("sponsor_name", StringType()),
        StructField("sponsor_type", StringType()),
        StructField("industry_segment", StringType()),
        StructField("country_code", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "borrower": StructType([
        StructField("borrower_id", LongType()),
        StructField("borrower_type", StringType()),
        StructField("full_name", StringType()),
        StructField("country_of_residence", StringType()),
        StructField("city_of_residence", StringType()),
        StructField("annual_income", DoubleType()),
        StructField("annual_revenue", DoubleType()),
        StructField("annual_ebit", DoubleType()),
        StructField("is_deceased", BooleanType()),
        StructField("current_internal_credit_rating", StringType()),
        StructField("current_external_credit_rating", StringType()),
        StructField("external_credit_scoring", IntegerType()),
        StructField("date_of_birth", DateType()),
        StructField("incorporation_date", DateType()),
        StructField("group_id", LongType()),
        StructField("created_at", TimestampType()),
    ]),
    "loan": StructType([
        StructField("loan_id", LongType()),
        StructField("loan_type", StringType()),
        StructField("origination_date", DateType()),
        StructField("maturity_date", DateType()),
        StructField("current_maturity_date", DateType()),
        StructField("currency_code", StringType()),
        StructField("channel_of_origination", StringType()),
        StructField("amortisation_type", StringType()),
        StructField("principal_balance", DoubleType()),
        StructField("accrued_interest_on_book", DoubleType()),
        StructField("accrued_interest_off_book", DoubleType()),
        StructField("balance_at_default", DoubleType()),
        StructField("ifrs_stage", StringType()),
        StructField("days_past_due", IntegerType()),
        StructField("default_date", DateType()),
        StructField("current_interest_rate", DoubleType()),
        StructField("current_interest_margin", DoubleType()),
        StructField("interest_rate_type", StringType()),
        StructField("product_code", StringType()),
        StructField("code_of_conduct_status", StringType()),
        StructField("is_non_performing", BooleanType()),
        StructField("write_off_flag", BooleanType()),
        StructField("created_at", TimestampType()),
    ]),
    "loan_borrower_link": StructType([
        StructField("loan_id", LongType()),
        StructField("borrower_id", LongType()),
        StructField("role_type", StringType()),
        StructField("linked_at", TimestampType()),
    ]),
    "collection_agent": StructType([
        StructField("collection_agent_id", LongType()),
        StructField("legal_name", StringType()),
        StructField("registration_number", StringType()),
        StructField("country_code", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "insurance_provider": StructType([
        StructField("insurance_provider_id", LongType()),
        StructField("legal_name", StringType()),
        StructField("registration_number", StringType()),
        StructField("country_code", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "insolvency_practitioner": StructType([
        StructField("insolvency_practitioner_id", LongType()),
        StructField("full_name", StringType()),
        StructField("registration_number", StringType()),
        StructField("country_code", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "receiver": StructType([
        StructField("receiver_id", LongType()),
        StructField("full_name", StringType()),
        StructField("registration_number", StringType()),
        StructField("country_code", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "rating_agency": StructType([
        StructField("rating_agency_id", LongType()),
        StructField("legal_name", StringType()),
        StructField("country_code", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "collateral": StructType([
        StructField("collateral_id", LongType()),
        StructField("collateral_type", StringType()),
        StructField("concerns_loan_id", LongType()),
        StructField("concerns_borrower_id", LongType()),
        StructField("valuation_date", DateType()),
        StructField("latest_valuation_amount", DoubleType()),
        StructField("collateral_currency", StringType()),
        StructField("collateral_insured", BooleanType()),
        StructField("insurance_coverage_amount", DoubleType()),
        StructField("insurance_provider_id", LongType()),
        StructField("activation_of_guarantee", BooleanType()),
        StructField("configuration", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "property_collateral": StructType([
        StructField("property_collateral_id", LongType()),
        StructField("collateral_id", LongType()),
        StructField("address_line", StringType()),
        StructField("city", StringType()),
        StructField("country_code", StringType()),
        StructField("postal_code", StringType()),
        StructField("building_area_m2", DoubleType()),
        StructField("lettable_area_m2", DoubleType()),
        StructField("occupied_area_m2", DoubleType()),
        StructField("condition_of_property", StringType()),
        StructField("completion_status", StringType()),
        StructField("current_market_status", StringType()),
        StructField("current_annual_passing_rent", DoubleType()),
        StructField("valuation_currency", StringType()),
        StructField("initial_valuation_date", DateType()),
        StructField("latest_valuation_date", DateType()),
        StructField("created_at", TimestampType()),
    ]),
    "forbearance_event": StructType([
        StructField("forbearance_event_id", LongType()),
        StructField("loan_id", LongType()),
        StructField("borrower_id", LongType()),
        StructField("start_date", DateType()),
        StructField("end_date", DateType()),
        StructField("forbearance_clause", StringType()),
        StructField("principal_forgiveness_amount", DoubleType()),
        StructField("repayment_step_up_amount", DoubleType()),
        StructField("interest_rate_under_forbearance", DoubleType()),
        StructField("clause_to_stop_forbearance", BooleanType()),
        StructField("description_of_forbearance", StringType()),
        StructField("type_identifier", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "enforcement_event": StructType([
        StructField("enforcement_event_id", LongType()),
        StructField("loan_id", LongType()),
        StructField("borrower_id", LongType()),
        StructField("insolvency_practitioner_id", LongType()),
        StructField("receiver_id", LongType()),
        StructField("contracted_date", DateType()),
        StructField("repossessed_date", DateType()),
        StructField("amount_outstanding_liabilities", DoubleType()),
        StructField("costs_accrued_to_buyer", DoubleType()),
        StructField("costs_at_end_of_sale", DoubleType()),
        StructField("court_appraisal_amount", DoubleType()),
        StructField("reserve_price_first_auction", DoubleType()),
        StructField("reserve_price_last_auction", DoubleType()),
        StructField("reserve_price_next_auction", DoubleType()),
        StructField("annual_insurance_payment", DoubleType()),
        StructField("type_identifier", StringType()),
        StructField("created_at", TimestampType()),
    ]),
    "external_collection_event": StructType([
        StructField("external_collection_event_id", LongType()),
        StructField("loan_id", LongType()),
        StructField("borrower_id", LongType()),
        StructField("collection_agent_id", LongType()),
        StructField("date_sent_to_agent", DateType()),
        StructField("date_returned_from_agent", DateType()),
        StructField("balance_amount_sent_to_agent", DoubleType()),
        StructField("quantity_returned_from_agent", DoubleType()),
        StructField("cash_recoveries", DoubleType()),
        StructField("costs_accrued", DoubleType()),
        StructField("repayment_plan", StringType()),
        StructField("principal_forgiveness", DoubleType()),
        StructField("registration_number", StringType()),
        StructField("created_at", TimestampType()),
    ]),
}

print("Schema definitions ready. Run next cell to load tables.")


# ---- CELL 2: Upload check ----

# Verify CSVs are uploaded
import os
csv_path = "/lakehouse/default/Files/nplo_csv"
if os.path.exists(csv_path):
    files = [f for f in os.listdir(csv_path) if f.endswith(".csv")]
    print("Found " + str(len(files)) + " CSV files in Files/nplo_csv/:")
    for f in sorted(files):
        print("  " + f)
else:
    print("ERROR: Files/nplo_csv/ not found!")
    print("Please upload the 14 CSV files from ontology2data/data_medium/ to Files/nplo_csv/ in the Lakehouse.")


# ---- CELL 3: Load all tables ----

tables_to_load = [
    "counterparty_group",
    "collection_agent",
    "insurance_provider",
    "insolvency_practitioner",
    "receiver",
    "rating_agency",
    "borrower",
    "loan",
    "loan_borrower_link",
    "collateral",
    "property_collateral",
    "forbearance_event",
    "enforcement_event",
    "external_collection_event",
]

print("Loading 14 NPLO tables...")
total = 0
for name in tables_to_load:
    try:
        path = "Files/nplo_csv/" + name + ".csv"
        df = spark.read.csv(path, header=True, schema=schemas[name])
        table_name = "dbo." + name
        df.write.mode("overwrite").format("delta").saveAsTable(table_name)
        count = spark.table(table_name).count()
        print("  " + name + ": " + str(count) + " rows")
        total += count
    except Exception as e:
        print("  ERROR loading " + name + ": " + str(e))

print("")
print("Done! " + str(total) + " total rows across " + str(len(tables_to_load)) + " tables.")


# ---- CELL 4: Verify ----

print("Table row counts:")
for name in tables_to_load:
    try:
        count = spark.table("dbo." + name).count()
        print("  dbo." + name + ": " + str(count))
    except Exception as e:
        print("  dbo." + name + ": ERROR - " + str(e))
