from __future__ import annotations

import argparse
import asyncio
import json
from datetime import datetime

from temporalio.client import Client

from .workflows import FetchPagerDutyAlertsWorkflow, SendSlackMessageWorkflow, SlackMessageInput

TASK_QUEUE = "pagerduty-slack"


def _workflow_id(prefix: str) -> str:
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    return f"{prefix}-{ts}"


async def main() -> None:
    parser = argparse.ArgumentParser(description="Start Temporal workflows")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("fetch-pagerduty", help="Run workflow to fetch PagerDuty incidents")

    slack = sub.add_parser("send-slack", help="Run workflow to send a Slack message")
    slack.add_argument("--text", required=True, help="Message text")

    args = parser.parse_args()

    client = await Client.connect("localhost:7233")

    if args.cmd == "fetch-pagerduty":
        handle = await client.start_workflow(
            FetchPagerDutyAlertsWorkflow.run,
            id=_workflow_id("fetch-pagerduty"),
            task_queue=TASK_QUEUE,
        )
        result = await handle.result()
        print(json.dumps(result, indent=2))
        return

    if args.cmd == "send-slack":
        handle = await client.start_workflow(
            SendSlackMessageWorkflow.run,
            SlackMessageInput(text=args.text),
            id=_workflow_id("send-slack"),
            task_queue=TASK_QUEUE,
        )
        result = await handle.result()
        print(json.dumps(result, indent=2))
        return


if __name__ == "__main__":
    asyncio.run(main())
