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

from coded_tools.industry.sap_cockpit.sap_mock_data import CHANGE_REQUESTS

logger = logging.getLogger(__name__)

MIN_COVERAGE_PCT = 80


class ChangeRequestValidatorTool(CodedTool):
    """
    CodedTool implementation which validates whether a change/transport
    request is safe to move to production, the equivalent of a release
    manager checking SE01/SE09/ChaRM before approving a transport.
    """

    def invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        :param args: An argument dictionary whose keys are the parameters
                to the coded tool and whose values are the values passed for them
                by the calling agent. This dictionary is to be treated as read-only.

                The argument dictionary expects the following keys:
                    "change_request_id" the transport/change request number, e.g. "DEVK900123"

        :param sly_data: A dictionary whose keys are defined by the agent hierarchy,
                but whose values are meant to be kept out of the chat stream.
                Keys expected for this implementation are:
                    None

        :return:
            In case of successful execution:
                A dictionary with the change request's test coverage, open defects,
                approvals on file, a computed risk level, and a go/no-go recommendation.
            otherwise:
                a text string an error message in the format:
                "Error: <error message>"
        """
        change_request_id: str = args.get("change_request_id", "")

        logger.debug(">>>>>>>>>>>>>>>>>>> Validating Change Request >>>>>>>>>>>>>>>>>>")
        logger.debug("change_request_id=%s", change_request_id)

        if not change_request_id:
            return "Error: 'change_request_id' is required, e.g. 'DEVK900123'."

        cr = CHANGE_REQUESTS.get(change_request_id.upper())
        if cr is None:
            return (
                f"Error: Change request '{change_request_id}' was not found. "
                f"Known change requests: {', '.join(CHANGE_REQUESTS.keys())}."
            )

        coverage = cr["unit_test_coverage_pct"]
        defects = cr["open_defects"]
        regression_run = cr["regression_tests_run"]

        risk_points = 0
        reasons = []
        if coverage < MIN_COVERAGE_PCT:
            risk_points += 2
            reasons.append(f"Unit test coverage is {coverage}%, below the {MIN_COVERAGE_PCT}% minimum.")
        if defects > 0:
            risk_points += 2
            reasons.append(f"{defects} open defect(s) linked to this change request.")
        if not regression_run:
            risk_points += 1
            reasons.append("Regression test suite has not been run.")
        if "Change Advisory Board" not in cr["approvals"]:
            risk_points += 1
            reasons.append("Change Advisory Board approval is missing.")

        if risk_points == 0:
            risk_level = "Low"
            recommendation = "Go: safe to transport to production."
        elif risk_points <= 2:
            risk_level = "Medium"
            recommendation = "Conditional go: address the open items below before transporting."
        else:
            risk_level = "High"
            recommendation = "No-go: do not transport to production until the open items are resolved."

        result = {
            "change_request_id": change_request_id.upper(),
            "description": cr["description"],
            "type": cr["type"],
            "target_system": cr["target_system"],
            "unit_test_coverage_pct": coverage,
            "open_defects": defects,
            "regression_tests_run": regression_run,
            "approvals_on_file": cr["approvals"],
            "requested_go_live": cr["requested_go_live"],
            "risk_level": risk_level,
            "risk_reasons": reasons,
            "recommendation": recommendation,
        }
        logger.debug("Change request validation result: %s", result)
        logger.debug(">>>>>>>>>>>>>>>>>>>DONE !!!>>>>>>>>>>>>>>>>>>")
        return result

    async def async_invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        Delegates to the synchronous invoke method for now.
        """
        return self.invoke(args, sly_data)
