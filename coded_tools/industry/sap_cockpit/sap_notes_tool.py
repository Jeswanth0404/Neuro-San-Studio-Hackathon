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
from typing import Union

from neuro_san.interfaces.coded_tool import CodedTool

from coded_tools.industry.sap_cockpit.sap_mock_data import SAP_NOTES

logger = logging.getLogger(__name__)


class SapNotesLookupTool(CodedTool):
    """
    CodedTool implementation which looks up the SAP Note that documents a
    given error code, the equivalent of a consultant searching the SAP
    Support Portal / Notes database.
    """

    def invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        :param args: An argument dictionary whose keys are the parameters
                to the coded tool and whose values are the values passed for them
                by the calling agent. This dictionary is to be treated as read-only.

                The argument dictionary expects the following keys:
                    "error_code" the SAP error/message code to look up, e.g. "M8081",
                        or an IDoc lookup key in the form "IDOC-<status_code>-<idoc_type>"

        :param sly_data: A dictionary whose keys are defined by the agent hierarchy,
                but whose values are meant to be kept out of the chat stream.
                Keys expected for this implementation are:
                    None

        :return:
            In case of successful execution:
                A dictionary with the SAP Note number, title, and recommended resolution.
            otherwise:
                a text string an error message in the format:
                "Error: <error message>"
        """
        error_code: str = args.get("error_code", "")

        logger.debug(">>>>>>>>>>>>>>>>>>> Looking Up SAP Note >>>>>>>>>>>>>>>>>>")
        logger.debug("error_code=%s", error_code)

        if not error_code:
            return "Error: 'error_code' is required."

        note = SAP_NOTES.get(error_code.upper())
        if note is None:
            return {
                "error_code": error_code,
                "found": False,
                "message": "No SAP Note on file for this error code in the current knowledge base.",
            }

        result = {
            "error_code": error_code.upper(),
            "found": True,
            "sap_note": note["note_number"],
            "title": note["title"],
            "recommended_resolution": note["resolution"],
        }
        logger.debug("SAP Note lookup result: %s", result)
        logger.debug(">>>>>>>>>>>>>>>>>>>DONE !!!>>>>>>>>>>>>>>>>>>")
        return result

    async def async_invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        Delegates to the synchronous invoke method for now.
        """
        return self.invoke(args, sly_data)
