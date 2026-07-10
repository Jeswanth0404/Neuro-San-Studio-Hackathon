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

from coded_tools.industry.sap_cockpit.sap_mock_data import IDOCS
from coded_tools.industry.sap_cockpit.sap_mock_data import SAP_NOTES
from coded_tools.industry.sap_cockpit.sap_mock_data import VENDORS

logger = logging.getLogger(__name__)

# Only these status codes represent an actual error state in real SAP systems.
ERROR_STATUS_CODES = {"51", "56", "29", "26", "02"}


class IdocMonitorTool(CodedTool):
    """
    CodedTool implementation which lists and decodes IDoc interface errors,
    the equivalent of a Basis engineer pulling up WE02/WE05 overnight.
    """

    def invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        :param args: An argument dictionary whose keys are the parameters
                to the coded tool and whose values are the values passed for them
                by the calling agent. This dictionary is to be treated as read-only.

                The argument dictionary expects the following keys:
                    "idoc_type" (optional) filter by IDoc basic type, e.g. "INVOIC02"
                    "partner" (optional) filter by partner/vendor id, e.g. "100234"
                    "errors_only" (optional, default true) whether to only return
                        IDocs currently sitting in an error status

        :param sly_data: A dictionary whose keys are defined by the agent hierarchy,
                but whose values are meant to be kept out of the chat stream.
                Keys expected for this implementation are:
                    None

        :return:
            In case of successful execution:
                A dictionary with "error_idoc_count" and a list of "idocs", each
                decoded with its status meaning and the relevant SAP Note.
            otherwise:
                a text string an error message in the format:
                "Error: <error message>"
        """
        idoc_type: str = args.get("idoc_type", "")
        partner: str = args.get("partner", "")
        errors_only: bool = args.get("errors_only", True)

        logger.debug(">>>>>>>>>>>>>>>>>>> Scanning IDoc interface >>>>>>>>>>>>>>>>>>")
        logger.debug("idoc_type=%s partner=%s errors_only=%s", idoc_type, partner, errors_only)

        candidates: List[Dict[str, Any]] = IDOCS
        if idoc_type:
            candidates = [d for d in candidates if d["idoc_type"].lower() == idoc_type.lower()]
        if partner:
            candidates = [d for d in candidates if d["partner"] == partner]
        if errors_only:
            candidates = [d for d in candidates if d["status_code"] in ERROR_STATUS_CODES]

        decoded: List[Dict[str, Any]] = []
        for idoc in candidates:
            note_key = f"IDOC-{idoc['status_code']}-{idoc['idoc_type']}"
            note = SAP_NOTES.get(note_key, {})
            decoded.append(
                {
                    "idoc_number": idoc["idoc_number"],
                    "idoc_type": idoc["idoc_type"],
                    "direction": idoc["direction"],
                    "partner": VENDORS.get(idoc["partner"], {}).get("name", idoc["partner"]),
                    "status_code": idoc["status_code"],
                    "status_text": idoc["status_text"],
                    "failing_segment": idoc["segment"],
                    "detail": idoc["detail"],
                    "created": idoc["created"],
                    "sap_note": note.get("note_number", "n/a"),
                    "sap_note_title": note.get("title", "n/a"),
                    "recommended_resolution": note.get("resolution", "No matching SAP Note on file."),
                }
            )

        result = {
            "error_idoc_count": len(decoded),
            "idocs": decoded,
        }
        logger.debug("IDoc monitor result: %s", result)
        logger.debug(">>>>>>>>>>>>>>>>>>>DONE !!!>>>>>>>>>>>>>>>>>>")
        return result

    async def async_invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        Delegates to the synchronous invoke method for now.
        """
        return self.invoke(args, sly_data)
