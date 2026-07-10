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

import itertools
import logging
from typing import Any
from typing import Dict
from typing import List
from typing import Union

from neuro_san.interfaces.coded_tool import CodedTool

from coded_tools.industry.sap_cockpit.sap_mock_data import now_str

logger = logging.getLogger(__name__)

# A simple in-process counter to give each generated report a unique, readable id.
# This resets whenever the server process restarts, which is fine for demo purposes.
_incident_counter = itertools.count(1001)


class IncidentReportGeneratorTool(CodedTool):
    """
    CodedTool implementation which formats a complete, ready-to-send incident
    report in Markdown from the structured findings that upstream specialist
    agents (invoice, IDoc, pricing, change request) have already gathered.
    """

    def invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        :param args: An argument dictionary whose keys are the parameters
                to the coded tool and whose values are the values passed for them
                by the calling agent. This dictionary is to be treated as read-only.

                The argument dictionary expects the following keys:
                    "title" a short incident title, e.g. "Apex Steel invoice postings blocked"
                    "severity" one of "Low", "Medium", "High", "Critical"
                    "summary" a 1-3 sentence plain-language summary of what happened
                    "findings" a list of short strings, each one finding/fact gathered
                        by an investigating agent (e.g. "Invoice 5105601234 blocked by M8081")
                    "root_cause" (optional) a short root cause statement, if known
                    "recommended_actions" a list of short strings, each a recommended next step

        :param sly_data: A dictionary whose keys are defined by the agent hierarchy,
                but whose values are meant to be kept out of the chat stream.
                Keys expected for this implementation are:
                    None

        :return:
            In case of successful execution:
                A dictionary with an "incident_id", "generated_at" timestamp, and the
                full "report_markdown" text ready to paste into an email or ticket.
            otherwise:
                a text string an error message in the format:
                "Error: <error message>"
        """
        title: str = args.get("title", "")
        severity: str = args.get("severity", "Medium")
        summary: str = args.get("summary", "")
        findings: List[str] = args.get("findings", []) or []
        root_cause: str = args.get("root_cause", "")
        recommended_actions: List[str] = args.get("recommended_actions", []) or []

        logger.debug(">>>>>>>>>>>>>>>>>>> Generating Incident Report >>>>>>>>>>>>>>>>>>")
        logger.debug("title=%s severity=%s", title, severity)

        if not title:
            return "Error: 'title' is required."
        if not summary:
            return "Error: 'summary' is required."

        incident_id = f"INC-{next(_incident_counter)}"
        generated_at = now_str()

        findings_md = "\n".join(f"- {item}" for item in findings) if findings else "- None recorded."
        actions_md = (
            "\n".join(f"{i + 1}. {item}" for i, item in enumerate(recommended_actions))
            if recommended_actions
            else "1. None recorded."
        )
        root_cause_md = root_cause if root_cause else "Not yet confirmed."

        report_markdown = f"""# Incident Report {incident_id}

**Title:** {title}
**Severity:** {severity}
**Generated:** {generated_at}

## Summary
{summary}

## Findings
{findings_md}

## Root Cause
{root_cause_md}

## Recommended Actions
{actions_md}
"""

        result = {
            "incident_id": incident_id,
            "generated_at": generated_at,
            "severity": severity,
            "report_markdown": report_markdown,
        }
        logger.debug("Generated incident report %s", incident_id)
        logger.debug(">>>>>>>>>>>>>>>>>>>DONE !!!>>>>>>>>>>>>>>>>>>")
        return result

    async def async_invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        Delegates to the synchronous invoke method for now.
        """
        return self.invoke(args, sly_data)
