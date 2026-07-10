# Copyright © 2025-2026 Cognizant Technology Solutions Corp, www.cognizant.com.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# END COPYRIGHT
"""
Mock SAP data store shared by every SAP Cockpit coded tool.

None of this talks to a real SAP system. It exists so the SAP Cockpit
agent network has realistic, internally-consistent data to reason over
during a demo, without requiring a live SAP connection (RFC/BAPI/OData).

To point this at a real SAP system, replace the lookups in each coded
tool with calls to your own middleware, e.g.:
  - pyrfc / JCo for direct RFC/BAPI calls
  - an OData/API Hub Gateway service consumed over HTTPS
  - a message queue that already streams IDoc/appl-log status changes

The shapes of the dictionaries below intentionally mirror the fields you
would get back from the real transactions (MIR4, WE02, VK11/VK12, SE01/SE09)
so that swapping in a real backend later is a drop-in replacement.
"""

from datetime import datetime
from typing import Any
from typing import Dict
from typing import List

# ---------------------------------------------------------------------------
# Vendors
# ---------------------------------------------------------------------------
VENDORS: Dict[str, Dict[str, Any]] = {
    "100234": {"name": "Apex Steel", "country": "US", "payment_terms": "NET30"},
    "100567": {"name": "Global Traders Inc", "country": "SG", "payment_terms": "NET45"},
    "100789": {"name": "Bright Metals Co", "country": "DE", "payment_terms": "NET30"},
}


def find_vendor_id_by_name(name: str) -> str:
    """
    :param name: A vendor name, or partial vendor name, case-insensitive.
    :return: The matching vendor id, or an empty string if none matched.
    """
    if not name:
        return ""
    needle = name.strip().lower()
    for vendor_id, info in VENDORS.items():
        if needle in info["name"].lower():
            return vendor_id
    return ""


# ---------------------------------------------------------------------------
# Invoices (MIR4 / MIRO style data, transaction code MIR4)
# ---------------------------------------------------------------------------
INVOICES: List[Dict[str, Any]] = [
    {
        "invoice_id": "5105601234",
        "vendor_id": "100234",
        "po_number": "4500019876",
        "amount": 84250.00,
        "currency": "USD",
        "posting_date": "2026-07-08",
        "status": "Blocked",
        "error_code": "M8081",
        "error_message": "Price variance for material 100-2045 exceeds tolerance limit PP (2.0%)",
    },
    {
        "invoice_id": "5105601235",
        "vendor_id": "100234",
        "po_number": "4500019877",
        "amount": 12980.50,
        "currency": "USD",
        "posting_date": "2026-07-09",
        "status": "Blocked",
        "error_code": "F5152",
        "error_message": "Tax code V1 in the invoice differs from tax code V0 in purchase order",
    },
    {
        "invoice_id": "5105601290",
        "vendor_id": "100567",
        "po_number": "4500020012",
        "amount": 5400.00,
        "currency": "SGD",
        "posting_date": "2026-07-09",
        "status": "Blocked",
        "error_code": "M8089",
        "error_message": "Quantity invoiced (500 PC) exceeds quantity delivered (420 PC)",
    },
    {
        "invoice_id": "5105601301",
        "vendor_id": "100789",
        "po_number": "4500020055",
        "amount": 30250.00,
        "currency": "EUR",
        "posting_date": "2026-07-07",
        "status": "Posted",
        "error_code": "",
        "error_message": "",
    },
]

# ---------------------------------------------------------------------------
# IDocs (WE02 / WE05 style data)
# ---------------------------------------------------------------------------
IDOCS: List[Dict[str, Any]] = [
    {
        "idoc_number": "0000000001234567",
        "idoc_type": "INVOIC02",
        "direction": "Inbound",
        "partner": "100234",
        "status_code": "51",
        "status_text": "Error: Application document not posted",
        "segment": "E1EDP26",
        "detail": "Batch input session terminated: quantity/price tolerance check failed (linked to invoice 5105601234)",
        "created": "2026-07-09 02:14:07",
    },
    {
        "idoc_number": "0000000001234599",
        "idoc_type": "ORDERS05",
        "direction": "Inbound",
        "partner": "100567",
        "status_code": "56",
        "status_text": "Error during syntax check of IDoc (outbound)",
        "segment": "E1EDK01",
        "detail": "Mandatory field BSART (order type) is blank",
        "created": "2026-07-09 03:02:41",
    },
    {
        "idoc_number": "0000000001234610",
        "idoc_type": "DESADV01",
        "direction": "Outbound",
        "partner": "100789",
        "status_code": "02",
        "status_text": "Error passed to port OK",
        "segment": "n/a",
        "detail": "tRFC connection to partner system timed out after 3 retries",
        "created": "2026-07-09 05:47:12",
    },
    {
        "idoc_number": "0000000001234655",
        "idoc_type": "INVOIC02",
        "direction": "Inbound",
        "partner": "100234",
        "status_code": "51",
        "status_text": "Error: Application document not posted",
        "segment": "E1EDK01",
        "detail": "Tax code mismatch between IDoc and referenced purchase order (linked to invoice 5105601235)",
        "created": "2026-07-09 06:55:33",
    },
]

# ---------------------------------------------------------------------------
# Pricing conditions (VK11/VK12/VK13 style data)
# ---------------------------------------------------------------------------
PRICING_CONDITIONS: Dict[str, Dict[str, Any]] = {
    "PR00": {
        "description": "Base price",
        "records": [
            {
                "material": "100-2045",
                "customer": "ALL",
                "sales_org": "US10",
                "current_value": 45.00,
                "currency": "USD",
                "unit": "PC",
            }
        ],
        "impacted_open_sales_orders": [
            {"sales_order": "0000031045", "customer": "500123", "quantity": 1200},
            {"sales_order": "0000031050", "customer": "500456", "quantity": 300},
            {"sales_order": "0000031062", "customer": "500789", "quantity": 8000},
        ],
        "impacted_contracts": [
            {"contract": "4600001123", "customer": "500123", "valid_to": "2026-12-31"},
        ],
    },
    "K007": {
        "description": "Customer-specific discount %",
        "records": [
            {
                "material": "ALL",
                "customer": "500123",
                "sales_org": "US10",
                "current_value": 3.5,
                "currency": "%",
                "unit": "%",
            }
        ],
        "impacted_open_sales_orders": [
            {"sales_order": "0000031045", "customer": "500123", "quantity": 1200},
        ],
        "impacted_contracts": [
            {"contract": "4600001123", "customer": "500123", "valid_to": "2026-12-31"},
        ],
    },
}

# ---------------------------------------------------------------------------
# Change requests / transport requests (SE01/SE09/SE10, ChaRM style data)
# ---------------------------------------------------------------------------
CHANGE_REQUESTS: Dict[str, Dict[str, Any]] = {
    "DEVK900123": {
        "description": "Update pricing procedure to include new freight condition ZFR1",
        "type": "Workbench",
        "target_system": "PRD",
        "unit_test_coverage_pct": 40,
        "open_defects": 2,
        "regression_tests_run": False,
        "approvals": ["Dev Lead"],
        "requested_go_live": "2026-07-11",
    },
    "DEVK900145": {
        "description": "Enhance vendor invoice tolerance check for material group 100",
        "type": "Workbench",
        "target_system": "PRD",
        "unit_test_coverage_pct": 92,
        "open_defects": 0,
        "regression_tests_run": True,
        "approvals": ["Dev Lead", "QA Lead", "Change Advisory Board"],
        "requested_go_live": "2026-07-12",
    },
    "DEVK900150": {
        "description": "Customizing change: new tax code V2 for EU cross-border sales",
        "type": "Customizing",
        "target_system": "PRD",
        "unit_test_coverage_pct": 65,
        "open_defects": 1,
        "regression_tests_run": False,
        "approvals": ["Dev Lead"],
        "requested_go_live": "2026-07-10",
    },
}

# ---------------------------------------------------------------------------
# SAP Notes knowledge base, keyed by the error code that triggers them
# ---------------------------------------------------------------------------
SAP_NOTES: Dict[str, Dict[str, Any]] = {
    "M8081": {
        "note_number": "2216478",
        "title": "MIRO/MIR4: Price variance exceeds tolerance limit PP",
        "resolution": (
            "Compare the invoice price against the PO net price and the tolerance keys in "
            "OMR6. Either post the invoice with a variance to a variance account after approval, "
            "or correct the PO price and re-invoice. Tolerance key PP governs percentage price "
            "variance per item."
        ),
    },
    "M8089": {
        "note_number": "2085531",
        "title": "MIRO/MIR4: Quantity invoiced exceeds quantity delivered",
        "resolution": (
            "Check tolerance key QI in OMR6 (quantity variance). Either wait for the remaining "
            "goods receipt, correct the invoiced quantity to match the GR, or release the block "
            "manually if the over-delivery is expected and approved."
        ),
    },
    "F5152": {
        "note_number": "1930846",
        "title": "Tax code on invoice differs from purchase order",
        "resolution": (
            "Verify the tax jurisdiction/tax code maintained on the vendor master and the PO. "
            "If the vendor's tax code changed after the PO was created, update the PO condition "
            "or correct the invoice tax code before reposting."
        ),
    },
    "IDOC-51-INVOIC02": {
        "note_number": "2360511",
        "title": "IDoc status 51 for INVOIC02: application document not posted",
        "resolution": (
            "Status 51 means the IDoc reached SAP but the underlying application (MIRO) rejected "
            "the posting. Use WE02/WE19 to inspect the failing segment, fix the root cause in "
            "the source document, then reprocess the IDoc with BD87."
        ),
    },
    "IDOC-56-ORDERS05": {
        "note_number": "1888204",
        "title": "IDoc status 56 for ORDERS05: syntax check error, mandatory field missing",
        "resolution": (
            "Status 56 indicates a partner-profile/segment definition mismatch, most often a "
            "mandatory field left blank by the sending system. Confirm the partner profile in "
            "WE20 and correct the mapping on the sending side, then resend the IDoc."
        ),
    },
    "IDOC-02-DESADV01": {
        "note_number": "1774931",
        "title": "IDoc status 02: error passed to port, tRFC timeout",
        "resolution": (
            "This is a communication-layer failure, not an application error. Check RFC "
            "destination health in SM59 and the tRFC queue in SM58 for the destination, then "
            "resend once connectivity is restored."
        ),
    },
}


def now_str() -> str:
    """
    :return: The current date/time formatted for use in generated incident reports.
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
