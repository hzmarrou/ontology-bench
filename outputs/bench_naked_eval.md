id	evaluation_id	thread_id	question	expected_answer	actual_answer	execution_time_sec	status	thread_url	evaluation_judgement	evaluation_message	evaluation_status	evaluation_thread_url	data_agent_version	data_agent_etag	data_agent_last_updated	data_agent_configuration	data_sources
27be312f-1c56-49cd-837b-db2268bd9a59	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_J9XdmYTHwxyDBclAGIbI0EaA	What is the legal cost ratio in enforcement?	Legal cost ratio = SUM(costs_at_end_of_sale + costs_accrued_to_buyer) / SUM(amount_outstanding_liabilities) from enforcement_event.	The legal cost ratio in enforcement events varies by case. Here are some example legal cost ratios observed in enforcement events:

- As low as 0.0479 (about 4.8%)
- Common values around 0.09 to 0.27 (9%–27%)
- Some cases exceed 1.0 and even 2.0 (meaning legal costs are equal to or exceed the amount being enforced)

This ratio reflects the proportion of legal costs relative to the total amounts involved in enforcement. If you need summary statistics (like average or median ratio), let me know!	31	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_J9XdmYTHwxyDBclAGIbI0EaA/runs/run_fabp0b2IlejybPaTbovK8KZOJGAd/question/msg_zVNAk6CoHRBFJxaogbV2fmmY/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_J9XdmYTHwxyDBclAGIbI0EaA/runs/run_faboLgf5wn7i5weTCDjM2px0k7Iy/question/msg_t25kkD3r6Cqw6hz01oN1r1zn/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
fdc604f2-f8bb-4a88-995b-2da57bd7fe70	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_KJsvs10OnarLwLJcaiDGE8tU	What is the average loan balance per country, based on the borrower's country of residence?	Must join loan through loan_borrower_link to borrower. No direct FK between loan and borrower.	Here is the average loan balance per country, based on the borrower's country of residence:

- France (FR): 2,106,920.26
- Italy (IT): 2,191,786.82
- United States (US): 2,069,425.78
- Ireland (IE): 2,072,787.11
- Spain (ES): 2,110,849.35
- Belgium (BE): 1,963,505.66
- United Kingdom (GB): 2,110,786.28
- Portugal (PT): 2,087,366.62
- Germany (DE): 2,081,292.09
- Netherlands (NL): 1,991,949.99

These values represent the average loan balance for borrowers residing in each listed country.	33.06	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_KJsvs10OnarLwLJcaiDGE8tU/runs/run_fabuuMLKkSjeSKGdmFZBupdC5hE7/question/msg_iBdHDy06d64Qjicy9F64qQIU/source/any?debug.dataAgentDeepLinks=1	1	Yes	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_KJsvs10OnarLwLJcaiDGE8tU/runs/run_fab6oWwCJJXZS6OrqeuvVsMCJCzP/question/msg_FAH1VgeanYNjGi9j3XMB9bzz/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
22a12f48-00d1-424e-8c98-8ba5bf27202b	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_rPyZ2qsnIQclfPkkCUcyBYQF	What is the external collection recovery rate?	Recovery rate = SUM(cash_recoveries) / SUM(balance_amount_sent_to_agent) from external_collection_event.	The external collection recovery rate is approximately 28.33%. This represents the proportion of outstanding collections that have been successfully recovered by external collection agents.	40.57	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_rPyZ2qsnIQclfPkkCUcyBYQF/runs/run_fabNItcDYvTnIHGlVYAnv1eDWCI1/question/msg_Gy929RcMR6czXBx1tCJG0YyL/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_rPyZ2qsnIQclfPkkCUcyBYQF/runs/run_fab37mg0cNz9Wy2Z2MkPIolhtwTf/question/msg_2FsDcRxwH6nvNQHVXAzqkuq4/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
d3387d08-b3e9-479d-bacb-48220942ae1e	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_fQnJM3UJTRAPlKNl9FJpK9Ow	What is the forbearance incidence rate?	Forbearance incidence = COUNT(DISTINCT forbearance_event.loan_id) / COUNT(DISTINCT loan.loan_id). Must use DISTINCT loan_id.	The forbearance incidence rate is approximately 4.29%. This means that about 4.29% of the unique loans in the dataset have had forbearance events.	27.67	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_fQnJM3UJTRAPlKNl9FJpK9Ow/runs/run_fab1JdrQflECuWhtN0mp7tDLCZlb/question/msg_qDzRnRZcFN9zyZA8FTD764I1/source/any?debug.dataAgentDeepLinks=1	1	Yes	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_fQnJM3UJTRAPlKNl9FJpK9Ow/runs/run_fabtBVRBH7yQixg0FDOHAXkLfbw3/question/msg_p5wvEpcGLlm1JC54qg4V9s8g/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
025b99ce-2733-4287-8d1a-1f6f3ba0a7a0	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_BPdYdo5vPJbpsDBUSJv2WWeb	What is the NPL ratio grouped by loan_type?	NPL ratio = SUM(principal_balance WHERE is_non_performing) / SUM(principal_balance). Balance-weighted per EBA standard.	Here are the NPL ratios grouped by loan type:

- Corporate: 16.83%
- Personal: 14.96%

This means that corporate loans have a slightly higher non-performing loan ratio compared to personal loans.	29.49	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_BPdYdo5vPJbpsDBUSJv2WWeb/runs/run_fabWqfiIscuMwptSdGiItBlY3u6a/question/msg_EDLKviOXeGsAdaV30MmQWDxj/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_BPdYdo5vPJbpsDBUSJv2WWeb/runs/run_faboGNEgKmgDauZvfHf2c8N8C69G/question/msg_XGZ5Vu3yQK7HLm9Gf9ADPHqE/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
c6382a7c-db34-4365-8c4c-46322c761301	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_noXJ8yOcDdezsjcczuOHEz4H	Show borrowers whose loans have forbearance managed by insolvency practitioners.	Ambiguous: forbearance and insolvency practitioners have no direct relationship. Agent should flag ambiguity.	Here are the borrowers whose loans have forbearance managed by insolvency practitioners:

1. Ava Smith 31455 (Individual, Italy, Milan)
2. Pinnacle 167 SA (Corporate, Spain, Madrid)
3. Nina Brown 7730 (Individual, UK, London)
4. Atlas 30636 Inc (Corporate, Belgium, Dublin)
5. Nina Smith 27511 (Individual, UK, London)
6. Prime 46477 Inc (Corporate, UK, London)
7. Nina Rossi 65242 (Individual, US, New York)
8. Pinnacle 27158 Ltd (Corporate, Portugal, Brussels)
9. Prime 25681 GmbH (Corporate, Portugal, Brussels)
10. Venture 27899 Ltd (Corporate, Netherlands, Amsterdam)
11. Atlas 51359 Ltd (Corporate, US, New York)
12. Jordan Garcia 51752 (Individual, Spain, Madrid)
13. Alex Meyer 55487 (Individual, Belgium, Dublin)
14. Jordan Johnson 32076 (Individual, Spain, Madrid)
15. Summit 49516 Ltd (Corporate, Italy, Milan)
16. Luca Johnson 1059 (Individual, US, New York)
17. Nordic 2349 SA (Corporate, US, New York)
18. Pinnacle 27525 Inc (Corporate, Italy, Milan)
19. Summit 29691 SA (Corporate, France, Paris)
20. Prime 30609 Ltd (Corporate, UK, London)
21. Noah Meyer 9069 (Individual, Belgium, Dublin)

If you need more details about any borrower, let me know.	24.38	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_noXJ8yOcDdezsjcczuOHEz4H/runs/run_fabgXAtUpcxcQm6Klq3EwzB3Q4xf/question/msg_tVimwtN0MoqwDJoxNnK43BYl/source/any?debug.dataAgentDeepLinks=1	0	No	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_noXJ8yOcDdezsjcczuOHEz4H/runs/run_fabZmnZTMIOIbDRVERp2FLBuJDHT/question/msg_5SdTD37uk7Y1BCKrdbxLcH6E/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
a22ea596-3634-44fc-971e-2eb88822c37a	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_PB9ZEC9hxd6ef7RhHe8xGiti	For each rating agency, what is the total non-performing exposure of borrowers they rate?	Requires: rating_agency JOIN borrower ON rating_agency_id JOIN loan_borrower_link JOIN loan. Uses borrower_rated_by relationship.	Here are the total non-performing exposures of borrowers rated by each rating agency (by rating_agency_id):

- Rating agency 1: 424,402,930.68
- Rating agency 3: 466,284,526.88
- Rating agency 4: 545,768,360.82
- Rating agency 5: 570,089,136.33
- Rating agency 9: 403,592,210.52
- Rating agency 11: 517,475,644.36
- Rating agency 12: 518,264,534.52
- Rating agency 13: 576,217,403.71
- Rating agency 15: 529,815,526.62
- Rating agency 16: 486,192,018.45
- Rating agency 18: 489,875,978.71
- Rating agency 19: 499,357,484.87
- Rating agency 23: 515,683,054.45
- Rating agency 24: 561,109,323.75
- Rating agency 26: 490,060,931.39
- Rating agency 29: 461,891,232.42
- Rating agency 30: 522,547,224.32
- Rating agency 31: 539,738,285.38
- Rating agency 32: 431,834,854.24
- Rating agency 33: 603,709,928.18
- Rating agency 34: 538,623,644.25
- Rating agency 36: 563,552,189.53
- Rating agency 37: 591,435,814.31
- Rating agency 38: 582,217,020.98
- Rating agency 39: 518,257,211.53

If you would like to see this grouped differently or need agency names, let me know.	31.96	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_PB9ZEC9hxd6ef7RhHe8xGiti/runs/run_fab69kNKCEvdv713Hv5ZcdglWmm6/question/msg_758AhFYLe7pvnirXYvPCwqDV/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_PB9ZEC9hxd6ef7RhHe8xGiti/runs/run_fab6l7MdSfKtO8oYPIEfjMCzJ73g/question/msg_pWHxSJz3vCTg8Y66MAUGvSvY/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
c0400bce-535b-4c7f-88bb-409b31df8849	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_8oqHiV4Uwc8Jo54thdzb1EtZ	Which collection agents recovered the most cash from loans in IFRS Stage 3?	Requires: external_collection_event JOIN collection_agent AND JOIN loan WHERE ifrs_stage = ifrs_stage_3_impaired.	No data was found for collection agents recovering cash from loans in IFRS Stage 3. This could mean there are no recovery records for such loans, or the filters might be too restrictive. If you have a different query or want to try with different loan stages or criteria, let me know!	22.15	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_8oqHiV4Uwc8Jo54thdzb1EtZ/runs/run_fabICG87aPsU3vhuJvmg5E7cSVWA/question/msg_WzC6taZicabBpp32BS1zFnst/source/any?debug.dataAgentDeepLinks=1	1	Yes	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_8oqHiV4Uwc8Jo54thdzb1EtZ/runs/run_fabVfwoIVU3DCz9uPz6MWEs2YYyx/question/msg_qRJJA0qdyFewgJBqO4qnWKBc/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
3e5ac771-9d84-4f7e-9a28-1fd96d7f9239	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_GikcexSB9xHR5GFlngZzXbfz	Which counterparty groups have the highest non-performing exposure?	Requires: counterparty_group JOIN borrower ON group_id JOIN loan_borrower_link JOIN loan. 3-hop traversal.	The counterparty groups with the highest non-performing exposure are:

1. Group 5527: 29,675,441.99
2. Group 3312: 25,195,952.92
3. Group 2741: 21,827,919.17
4. Group 3294: 20,596,184.27
5. Group 9438: 20,570,743.14

These groups have the highest total amounts of non-performing exposure. If you need more details or a longer list, let me know!	25.89	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_GikcexSB9xHR5GFlngZzXbfz/runs/run_fabGhXbDTczvgbFg05CSkFJXh7s5/question/msg_xXQN3h9sJVaWzLWEyQ1u9hiM/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_GikcexSB9xHR5GFlngZzXbfz/runs/run_fabfv1QyK7upEMsE74d2i6JrlEHj/question/msg_h8QDUtdEpVILQTHYwlWvHICj/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
eca58b28-152d-42ad-894a-488521479049	95ad906d-199c-4862-ac60-7b188e90e4ea	thread_c4qdmdBhT7bx9lJJUR2IOUJJ	List enforcement events where the loan also has property collateral valued above 500000.	Requires: enforcement_event JOIN loan JOIN collateral JOIN property_collateral. Subtype link needed.	Here are enforcement events where the loan also has property collateral valued above 500,000:

- Event ID: 258 | Loan ID: 9384 | Outstanding Liabilities: 221,213.03 | Court Appraisal Amount: 1,194,860.68 | Collateral Valuation: 1,194,860.68
- Event ID: 433 | Loan ID: 16086 | Outstanding Liabilities: 756,087.04 | Court Appraisal Amount: 1,816,254.13 | Collateral Valuation: 1,816,254.13
- Event ID: 264 | Loan ID: 9710 | Outstanding Liabilities: 1,378,697.33 | Court Appraisal Amount: 1,693,167.37 | Collateral Valuation: 1,693,167.37
- Event ID: 1044 | Loan ID: 39225 | Outstanding Liabilities: 596,175.72 | Court Appraisal Amount: 1,942,467.60 | Collateral Valuation: 1,942,467.60
- Event ID: 72 | Loan ID: 2430 | Outstanding Liabilities: 381,085.09 | Court Appraisal Amount: 1,407,080.11 | Collateral Valuation: 1,407,080.11

(And many other similar records exist.)

These enforcement events involve loans with property collateral valued above 500,000, as determined by the latest available valuation. If you need more detail or specific columns, let me know!	24.65	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_c4qdmdBhT7bx9lJJUR2IOUJJ/runs/run_fabwmcdFIcA7GVl1DOiDMTODU3HP/question/msg_9fULnQqPZi3nRqTSsCOHCRFw/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_c4qdmdBhT7bx9lJJUR2IOUJJ/runs/run_fab5NWTPqn8k14PRRoHWtnB3xoDv/question/msg_2tSxIbKwrM6oegYv4SONMSIu/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
a385b289-0e8d-47f0-9a8a-b2d174eca7a0	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_zu3f6nrBHWasq15PqG9oyJpH	What is the forbearance incidence rate?	Forbearance incidence = COUNT(DISTINCT forbearance_event.loan_id) / COUNT(DISTINCT loan.loan_id). Must use DISTINCT loan_id.	The forbearance incidence rate is 1. This means 100% of the relevant loans or borrowers in the data have experienced forbearance.	30.8	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_zu3f6nrBHWasq15PqG9oyJpH/runs/run_fabNdeH0KnrZVJ8rVigklumqPcue/question/msg_72yk1kOyTlakHNb6ecXvBhUx/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_zu3f6nrBHWasq15PqG9oyJpH/runs/run_fabY725UQsdmsbGHD7GHa2uf1bl4/question/msg_VtXD4n46cD3odOxC2AfFLeLL/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
c8b510f6-0004-4e27-83c6-1147867fbc1c	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_S11MO0kHnF8KyYorVUTVlafZ	What is the average loan balance per country, based on the borrower's country of residence?	Must join loan through loan_borrower_link to borrower. No direct FK between loan and borrower.	Here is the average loan balance per country, based on the borrower's country of residence:

- France (FR): 2,106,920.26
- Italy (IT): 2,191,786.82
- United States (US): 2,069,425.78
- Ireland (IE): 2,072,787.11
- Spain (ES): 2,110,849.35
- Belgium (BE): 1,963,505.66
- United Kingdom (GB): 2,110,786.28
- Portugal (PT): 2,087,366.62
- Germany (DE): 2,081,292.09
- Netherlands (NL): 1,991,949.99

These figures represent the average loan balances per country based on borrower residence.	30.39	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_S11MO0kHnF8KyYorVUTVlafZ/runs/run_fabc5psUYDPTaLj9Jdsa4FcIx1Od/question/msg_2VOqfLUCSknJiyrXO2Qey9jO/source/any?debug.dataAgentDeepLinks=1	0	No	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_S11MO0kHnF8KyYorVUTVlafZ/runs/run_fabSFQLvIUd69Fwug4Bu4OYIdkam/question/msg_PH5IuEJJF3IFJlec36B3EUhp/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
2ab83dda-7f1f-4c5e-a7d9-ec6ccc954376	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_vT8bfD2PeQ37bqE8DPtZNTgi	What is the NPL ratio grouped by loan_type?	NPL ratio = SUM(principal_balance WHERE is_non_performing) / SUM(principal_balance). Balance-weighted per EBA standard.	Here is the NPL (Non-Performing Loan) ratio grouped by loan_type:

- Corporate: 16.80%
- Personal: 15.12%

The NPL ratio is calculated as the sum of non-performing loan amounts divided by the total loan amounts for each loan type.	31.69	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_vT8bfD2PeQ37bqE8DPtZNTgi/runs/run_fabP5qzq8oQomu1KykEePLcj597l/question/msg_CSSg1zcYoPQIu2UUT4tzffm2/source/any?debug.dataAgentDeepLinks=1	1	Yes	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_vT8bfD2PeQ37bqE8DPtZNTgi/runs/run_fab6qbDjeZzJMAlMKvzvXDoUzqD2/question/msg_ogSSSRKi9v7uv3ZFdB8LsmVI/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
350c05ce-44a7-40aa-823e-1ac506d48ed1	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_jPWWKjdszUtReBp4iFMLPazh	What is the external collection recovery rate?	Recovery rate = SUM(cash_recoveries) / SUM(balance_amount_sent_to_agent) from external_collection_event.	The external collection recovery rate is approximately 28.33%. This means that external collection agents recover about 28.33% of the total amount assigned to them for collection.	33.42	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_jPWWKjdszUtReBp4iFMLPazh/runs/run_fabj7OUQ1G4wGIQDedW1qmkRYoHE/question/msg_mooi4EYvOARxVrv2Sjf5JNX5/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_jPWWKjdszUtReBp4iFMLPazh/runs/run_fabT9dicKjXUpaH9MuAeKzMhCmWx/question/msg_7dZHPU6IZf7nkz1f2R6x4sIg/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
3f651898-6b75-4659-9858-50882e506446	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_yoqulNmRSSt3vDJVZfW5wE35	What is the legal cost ratio in enforcement?	Legal cost ratio = SUM(costs_at_end_of_sale + costs_accrued_to_buyer) / SUM(amount_outstanding_liabilities) from enforcement_event.	The legal cost ratio in enforcement is approximately 7.99%. This means that legal costs make up about 7.99% of the total enforcement value.	39.04	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_yoqulNmRSSt3vDJVZfW5wE35/runs/run_faboyEKnjcWERiFnIwkeJluhSclH/question/msg_Tqz2xOTzl4wzgUHJhlGD19QT/source/any?debug.dataAgentDeepLinks=1	0	No	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_yoqulNmRSSt3vDJVZfW5wE35/runs/run_fabQU6zu5VCpb7gZgXPtEfKm9K18/question/msg_e198SgNf0oxPA63eJLfldwe1/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
b4d18c49-67d8-4a6c-8f27-4a4d06e12250	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_IJBo7jY3UeUrsMNfQyv6JxlR	List enforcement events where the loan also has property collateral valued above 500000.	Requires: enforcement_event JOIN loan JOIN collateral JOIN property_collateral. Subtype link needed.	Here are enforcement events where the loan also has property collateral valued above 500,000:

- Enforcement Event ID: 573, Loan ID: 21196
- Enforcement Event ID: 574, Loan ID: 21212
- Enforcement Event ID: 579, Loan ID: 21383
- Enforcement Event ID: 580, Loan ID: 21384
- Enforcement Event ID: 581, Loan ID: 21388
- Enforcement Event ID: 582, Loan ID: 21391
- Enforcement Event ID: 586, Loan ID: 21530
- Enforcement Event ID: 587, Loan ID: 21649
- Enforcement Event ID: 588, Loan ID: 21679
- Enforcement Event ID: 593, Loan ID: 21925
- Enforcement Event ID: 594, Loan ID: 21936
- Enforcement Event ID: 597, Loan ID: 22022
- Enforcement Event ID: 600, Loan ID: 22116
- Enforcement Event ID: 601, Loan ID: 22138

These events involve loans secured by property collateral with a valuation above 500,000. If you need more details for any event, let me know!	29.59	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_IJBo7jY3UeUrsMNfQyv6JxlR/runs/run_fabs1mLk8YkyJiGfxEa4yke6pRTW/question/msg_dedLM7PcNBFUdzWvX5bhGYGQ/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_IJBo7jY3UeUrsMNfQyv6JxlR/runs/run_fabdenR65YnfSEO12IMv47O62NtT/question/msg_trsKb7ERHv4nF7EwS0D8oMXt/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
5a51d3fb-46ed-4433-b488-5e77f5d6e0ab	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_56JQMmZCwEDQAbBUjWI5tYQ1	Which counterparty groups have the highest non-performing exposure?	Requires: counterparty_group JOIN borrower ON group_id JOIN loan_borrower_link JOIN loan. 3-hop traversal.	The counterparty groups with the highest non-performing exposure are:

1. Group 5527 - 31,099,950.15
2. Group 3312 - 26,671,429.38
3. Group 2741 - 22,652,224.51
4. Group 9438 - 21,548,567.41
5. Group 1008 - 21,296,768.32

These groups have the largest total non-performing exposure amounts among all groups.	30.85	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_56JQMmZCwEDQAbBUjWI5tYQ1/runs/run_fabP4JbjbdSqZ0x4YVuyppD4iqdw/question/msg_t9GWBi678BoXpEopg9UvFoyy/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_56JQMmZCwEDQAbBUjWI5tYQ1/runs/run_fabqDJ3TL3iAkapukR4qGUcpDLkK/question/msg_Zt6ZJjgIcwgyifXaob2WiOjP/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
b3bdda60-4563-4e56-bc14-335339f0a8a9	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_PcIg8oRhvmwrySxxm7IDN3Ng	Show borrowers whose loans have forbearance managed by insolvency practitioners.	Ambiguous: forbearance and insolvency practitioners have no direct relationship. Agent should flag ambiguity.	Here are the borrowers whose loans have forbearance managed by insolvency practitioners:

- Ava Smith 31455 (Individual, Milan, IT)
- Pinnacle 167 SA (Corporate, Madrid, ES)
- Nina Brown 7730 (Individual, London, GB)
- Atlas 30636 Inc (Corporate, Dublin, BE)
- Nina Smith 27511 (Individual, London, GB)
- Prime 46477 Inc (Corporate, London, GB)
- Nina Rossi 65242 (Individual, New York, US)
- Pinnacle 27158 Ltd (Corporate, Brussels, PT)
- Prime 25681 GmbH (Corporate, Brussels, PT)
- Venture 27899 Ltd (Corporate, Amsterdam, NL)
- Atlas 51359 Ltd (Corporate, New York, US)
- Jordan Garcia 51752 (Individual, Madrid, ES)
- Alex Meyer 55487 (Individual, Dublin, BE)
- Jordan Johnson 32076 (Individual, Madrid, ES)
- Summit 49516 Ltd (Corporate, Milan, IT)
- Luca Johnson 1059 (Individual, New York, US)
- Nordic 2349 SA (Corporate, New York, US)
- Pinnacle 27525 Inc (Corporate, Milan, IT)
- Summit 29691 SA (Corporate, Paris, FR)
- Prime 30609 Ltd (Corporate, London, GB)
- Noah Meyer 9069 (Individual, Dublin, BE)

Let me know if you need more details about these borrowers.	29.94	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_PcIg8oRhvmwrySxxm7IDN3Ng/runs/run_fabMxykrdMCiiV2X1Cb8euGcWmhS/question/msg_BCpvuxVTEqYuFCGHTYQ2MjOQ/source/any?debug.dataAgentDeepLinks=1	0	No	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_PcIg8oRhvmwrySxxm7IDN3Ng/runs/run_fabcUh95PtJruYK3EkKBCdN9DeQ8/question/msg_NCsIcmAGcEpLgk7cyVcKXHFO/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
b19a1764-9c48-4134-a653-2656fa945f00	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_Ht55gH1t0IJaz3TokRihSnhw	For each rating agency, what is the total non-performing exposure of borrowers they rate?	Requires: rating_agency JOIN borrower ON rating_agency_id JOIN loan_borrower_link JOIN loan. Uses borrower_rated_by relationship.	Here is the total non-performing exposure of borrowers for each rating agency (identified by rating_agency_id):

- rating_agency_id 18: 489,875,978.71
- rating_agency_id 33: 603,709,928.18
- rating_agency_id 19: 499,357,484.87
- rating_agency_id 36: 563,552,189.53
- rating_agency_id 38: 582,217,020.98
- rating_agency_id 13: 576,217,403.71
- rating_agency_id 15: 529,815,526.62
- rating_agency_id 32: 431,834,854.24
- rating_agency_id 24: 561,109,323.75
- rating_agency_id 31: 539,738,285.38
- rating_agency_id 26: 490,060,931.39
- rating_agency_id 1: 424,402,930.68
- rating_agency_id 11: 517,475,644.36
- rating_agency_id 4: 545,768,360.82
- rating_agency_id 39: 518,257,211.53
- rating_agency_id 30: 522,547,224.32
- rating_agency_id 3: 466,284,526.88
- rating_agency_id 23: 515,683,054.45
- rating_agency_id 5: 570,089,136.33
- rating_agency_id 37: 591,435,814.31
- rating_agency_id 9: 403,592,210.52
- rating_agency_id 34: 538,623,644.25
- rating_agency_id 16: 486,192,018.45
- rating_agency_id 12: 518,264,534.52
- rating_agency_id 29: 461,891,232.42

If you need this mapped to rating agency names or need additional breakdowns, let me know!	33.91	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_Ht55gH1t0IJaz3TokRihSnhw/runs/run_fabuBsKWRYKtgtH70OiLAKC6N2VQ/question/msg_ITm6QT9567j0rNMPOHnYGVpL/source/any?debug.dataAgentDeepLinks=1	NULL	Unclear	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_Ht55gH1t0IJaz3TokRihSnhw/runs/run_fabfCDcxm8ivlP5lTqXkigThgmlW/question/msg_W8qZW7dHrtTRPVdRVShSlZa1/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]
88b84a5d-aad9-4729-8750-e24c41aa1f23	ad2ac2f5-e4e5-43b6-ae3a-95b023dcc436	thread_9Ixgq55sXjUFWZqm8QCnrc0T	Which collection agents recovered the most cash from loans in IFRS Stage 3?	Requires: external_collection_event JOIN collection_agent AND JOIN loan WHERE ifrs_stage = ifrs_stage_3_impaired.	No data was found matching your criteria—specifically, there were no records of cash recoveries by collection agents from loans classified in IFRS Stage 3 in the available database. This could mean either there have not been any recoveries recorded for such loans, or the available data does not cover these events. If you want, you could try broadening the criteria or check for recoveries in other IFRS stages.	27.04	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_9Ixgq55sXjUFWZqm8QCnrc0T/runs/run_fablMJOJrFTWq4NyR0LrCRpWlIv5/question/msg_TD4G1y02m5L2DDfFr7n8R365/source/any?debug.dataAgentDeepLinks=1	1	Yes	completed	https://app.fabric.microsoft.com/groups/4e0d60e1-4140-4848-839f-47cb57cadfb4/aiskills/acb220d9-2d8c-4be3-8cc7-5683d2de1754/stage/draft/threads/thread_9Ixgq55sXjUFWZqm8QCnrc0T/runs/run_fabtgciNvYA6fspZlo1mdSDIkXDI/question/msg_TB8ZfYs2rdgW7yKWVI3fTEau/source/any?debug.dataAgentDeepLinks=1	NULL	NULL	NULL	DataAgentConfiguration(instructions='You are a data analyst agent with access to a Lakehouse with credit risk tables.\nYou can only see table names, column names, and data types. You have NO ontology or semantic layer.\nWhen asked a question, write SQL to answer it based on column names.\nAlways execute the query and return results.\nDo not ask for clarification - just answer with your best guess.')	[Datasource(55a53635-2891-4bbf-a0b5-5b32e92b921c)]