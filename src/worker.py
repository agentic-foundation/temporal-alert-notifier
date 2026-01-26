from __future__ import annotations

import asyncio

from temporalio.client import Client
from temporalio.worker import Worker

from . import activities
from .workflows import FetchPagerDutyAlertsWorkflow, SendSlackMessageWorkflow

TASK_QUEUE = "pagerduty-slack"


async def main() -> None:
    client = await Client.connect("localhost:7233")

    worker = Worker(
        client,
        task_queue=TASK_QUEUE,
        workflows=[FetchPagerDutyAlertsWorkflow, SendSlackMessageWorkflow],
        activities=[activities.fetch_pagerduty_alerts, activities.send_slack_message],
    )

    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
