from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import Any, Dict, Optional

from temporalio import workflow

with workflow.unsafe.imports_passed_through():
    from . import activities


@dataclass
class SlackMessageInput:
    text: str


@workflow.defn
class FetchPagerDutyAlertsWorkflow:
    @workflow.run
    async def run(self) -> Dict[str, Any]:
        return await workflow.execute_activity(
            activities.fetch_pagerduty_alerts,
            start_to_close_timeout=timedelta(seconds=30),
            retry_policy=workflow.RetryPolicy(
                initial_interval=timedelta(seconds=1),
                maximum_interval=timedelta(seconds=10),
                maximum_attempts=3,
            ),
        )


@workflow.defn
class SendSlackMessageWorkflow:
    @workflow.run
    async def run(self, input: SlackMessageInput) -> Dict[str, Any]:
        return await workflow.execute_activity(
            activities.send_slack_message,
            input.text,
            start_to_close_timeout=timedelta(seconds=30),
            retry_policy=workflow.RetryPolicy(
                initial_interval=timedelta(seconds=1),
                maximum_interval=timedelta(seconds=10),
                maximum_attempts=3,
            ),
        )
