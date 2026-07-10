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

from coded_tools.industry.sap_cockpit.sap_mock_data import PRICING_CONDITIONS

logger = logging.getLogger(__name__)


class PricingImpactTool(CodedTool):
    """
    CodedTool implementation which analyzes the impact of a proposed pricing
    condition change (e.g. VK11/VK12) before it is committed, so nobody
    changes a condition record blind.
    """

    def invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        :param args: An argument dictionary whose keys are the parameters
                to the coded tool and whose values are the values passed for them
                by the calling agent. This dictionary is to be treated as read-only.

                The argument dictionary expects the following keys:
                    "condition_type" the pricing condition type, e.g. "PR00" or "K007"
                    "new_value" the proposed new value for the condition record

        :param sly_data: A dictionary whose keys are defined by the agent hierarchy,
                but whose values are meant to be kept out of the chat stream.
                Keys expected for this implementation are:
                    None

        :return:
            In case of successful execution:
                A dictionary describing the current condition record(s), the
                proposed new value, the delta, and every open sales order and
                contract that would be affected by the change.
            otherwise:
                a text string an error message in the format:
                "Error: <error message>"
        """
        condition_type: str = args.get("condition_type", "")
        new_value = args.get("new_value", None)

        logger.debug(">>>>>>>>>>>>>>>>>>> Analyzing Pricing Impact >>>>>>>>>>>>>>>>>>")
        logger.debug("condition_type=%s new_value=%s", condition_type, new_value)

        if not condition_type:
            return "Error: 'condition_type' is required, e.g. 'PR00' or 'K007'."

        condition = PRICING_CONDITIONS.get(condition_type.upper())
        if condition is None:
            return (
                f"Error: Condition type '{condition_type}' was not found. "
                f"Known condition types: {', '.join(PRICING_CONDITIONS.keys())}."
            )

        if new_value is None:
            return "Error: 'new_value' is required to evaluate the impact of the change."

        try:
            new_value_f = float(new_value)
        except (TypeError, ValueError):
            return f"Error: 'new_value' must be numeric, got '{new_value}'."

        record = condition["records"][0]
        current_value_f = float(record["current_value"])
        delta = new_value_f - current_value_f
        pct_change = (delta / current_value_f * 100.0) if current_value_f else 0.0

        impacted_orders = condition["impacted_open_sales_orders"]
        impacted_contracts = condition["impacted_contracts"]
        total_quantity = sum(o["quantity"] for o in impacted_orders)
        estimated_value_impact = delta * total_quantity

        result = {
            "condition_type": condition_type.upper(),
            "description": condition["description"],
            "scope": {
                "material": record["material"],
                "customer": record["customer"],
                "sales_org": record["sales_org"],
            },
            "current_value": current_value_f,
            "proposed_value": new_value_f,
            "unit": record["unit"],
            "delta": round(delta, 4),
            "pct_change": round(pct_change, 2),
            "impacted_open_sales_orders": impacted_orders,
            "impacted_contracts": impacted_contracts,
            "total_impacted_quantity": total_quantity,
            "estimated_value_impact": round(estimated_value_impact, 2),
            "currency": record["currency"] if record["unit"] != "%" else "N/A (percentage condition)",
        }
        logger.debug("Pricing impact result: %s", result)
        logger.debug(">>>>>>>>>>>>>>>>>>>DONE !!!>>>>>>>>>>>>>>>>>>")
        return result

    async def async_invoke(self, args: Dict[str, Any], sly_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """
        Delegates to the synchronous invoke method for now.
        """
        return self.invoke(args, sly_data)
