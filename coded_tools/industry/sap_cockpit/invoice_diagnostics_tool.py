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

import logging
from typing import Any
from typing import Dict
from typing import List
from typing import Union

from neuro_san.interfaces.coded_tool import CodedTool

from coded_tools.industry.sap_cockpit.sap_mock_data import INVOICES
from coded_tools.industry.sap_cockpit.sap_mock_data import SAP_NOTES
from coded_tools.industry.sap_cockpit.sap_mock_data import VENDORS
from coded_tools.industry.sap_cockpit.sap_mock_data import find_vendor_id_by_name

logger = logging.getLogger(__name__)


class InvoiceDiagnosticsTool(CodedTool):
    """
    CodedTool implementation which investigates why one or more vendor invoices
    are blocked or failing to post, the equivalent of an FI consultant pulling
    up MIR4 and cross-referencing the error against SAP Notes.
    """

    def invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        :param args: An argument dictionary whose keys are the parameters
                to the coded tool and whose values are the values passed for them
                by the calling agent. This dictionary is to be treated as read-only.

                The argument dictionary expects the following keys:
                    "vendor_name" (optional) the vendor name, or part of it, e.g. "Apex Steel"
                    "invoice_id" (optional) a specific invoice document number to look up

                At least one of "vendor_name" or "invoice_id" should be provided.
                If neither is provided, all currently blocked invoices are returned.

        :param sly_data: A dictionary whose keys are defined by the agent hierarchy,
                but whose values are meant to be kept out of the chat stream.
                Keys expected for this implementation are:
                    None

        :return:
            In case of successful execution:
                A dictionary with a "vendor" (if resolvable), a list of "blocked_invoices"
                each including the error code, decoded error message, and the relevant
                SAP Note number/title/resolution, plus a "summary" count.
            otherwise:
                a text string an error message in the format:
                "Error: <error message>"
        """
        vendor_name: str = args.get("vendor_name", "")
        invoice_id: str = args.get("invoice_id", "")

        logger.debug(">>>>>>>>>>>>>>>>>>> Investigating Invoices >>>>>>>>>>>>>>>>>>")
        logger.debug("vendor_name=%s invoice_id=%s", vendor_name, invoice_id)

        vendor_id = ""
        if vendor_name:
            vendor_id = find_vendor_id_by_name(vendor_name)
            if not vendor_id:
                return f"Error: No vendor found matching '{vendor_name}'."

        candidates: List[Dict[str, Any]] = INVOICES
        if invoice_id:
            candidates = [inv for inv in candidates if inv["invoice_id"] == invoice_id]
            if not candidates:
                return f"Error: No invoice found with document number '{invoice_id}'."
        elif vendor_id:
            candidates = [inv for inv in candidates if inv["vendor_id"] == vendor_id]

        blocked = [inv for inv in candidates if inv["status"] != "Posted"]

        enriched: List[Dict[str, Any]] = []
        for inv in blocked:
            note = SAP_NOTES.get(inv["error_code"], {})
            enriched.append(
                {
                    "invoice_id": inv["invoice_id"],
                    "vendor": VENDORS.get(inv["vendor_id"], {}).get("name", inv["vendor_id"]),
                    "po_number": inv["po_number"],
                    "amount": inv["amount"],
                    "currency": inv["currency"],
                    "posting_date": inv["posting_date"],
                    "status": inv["status"],
                    "error_code": inv["error_code"],
                    "error_message": inv["error_message"],
                    "sap_note": note.get("note_number", "n/a"),
                    "sap_note_title": note.get("title", "n/a"),
                    "recommended_resolution": note.get("resolution", "No matching SAP Note on file."),
                }
            )

        result = {
            "vendor": VENDORS.get(vendor_id, {}).get("name") if vendor_id else None,
            "blocked_invoice_count": len(enriched),
            "blocked_invoices": enriched,
        }
        logger.debug("Invoice diagnostics result: %s", result)
        logger.debug(">>>>>>>>>>>>>>>>>>>DONE !!!>>>>>>>>>>>>>>>>>>")
        return result

    async def async_invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        Delegates to the synchronous invoke method for now.
        """
        return self.invoke(args, sly_data)
