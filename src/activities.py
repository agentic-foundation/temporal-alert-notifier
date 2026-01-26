from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import httpx


class PagerDutyError(RuntimeError):
    pass


class SlackError(RuntimeError):
    pass


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise ValueError(f"Missing required env var: {name}")
    return value


async def fetch_pagerduty_alerts() -> Dict[str, Any]:
    """Fetch PagerDuty incidents (alerts) and return a compact summary.

    Required env:
      - PAGERDUTY_API_TOKEN

    Optional env:
      - PAGERDUTY_FROM_EMAIL (recommended by PD API; used as 'From' header)
      - PAGERDUTY_STATUSES (comma-separated; default: triggered)
      - PAGERDUTY_LIMIT (default: 20)
    """

    token = _require_env("PAGERDUTY_API_TOKEN")
    from_email = os.environ.get("PAGERDUTY_FROM_EMAIL")

    statuses_raw = os.environ.get("PAGERDUTY_STATUSES", "triggered")
    statuses = [s.strip() for s in statuses_raw.split(",") if s.strip()]

    limit = int(os.environ.get("PAGERDUTY_LIMIT", "20"))

    headers = {
        "Authorization": f"Token token={token}",
        "Accept": "application/vnd.pagerduty+json;version=2",
    }
    if from_email:
        headers["From"] = from_email

    params: List[tuple[str, str]] = [("limit", str(limit))]
    for status in statuses:
        params.append(("statuses[]", status))

    url = "https://api.pagerduty.com/incidents"

    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.get(url, headers=headers, params=params)

    if resp.status_code >= 400:
        raise PagerDutyError(f"PagerDuty API error {resp.status_code}: {resp.text}")

    payload = resp.json()
    incidents = payload.get("incidents", [])

    items: List[Dict[str, Any]] = []
    for inc in incidents:
        items.append(
            {
                "id": inc.get("id"),
                "incident_number": inc.get("incident_number"),
                "title": inc.get("title"),
                "status": inc.get("status"),
                "html_url": inc.get("html_url"),
                "created_at": inc.get("created_at"),
                "service": (inc.get("service") or {}).get("summary"),
            }
        )

    return {
        "count": len(items),
        "statuses": statuses,
        "incidents": items,
    }


async def send_slack_message(text: str) -> Dict[str, Any]:
    """Send a Slack message to either a channel or a DM.

    Required env:
      - SLACK_BOT_TOKEN

    One of:
      - SLACK_CHANNEL (e.g. C0123...) to post to a channel
      - SLACK_USER_ID (e.g. U0456...) to DM a specific user

    Returns Slack API response fields for debugging.
    """

    token = _require_env("SLACK_BOT_TOKEN")

    channel = os.environ.get("SLACK_CHANNEL")
    user_id = os.environ.get("SLACK_USER_ID")
    if not channel and not user_id:
        raise ValueError("Set SLACK_CHANNEL or SLACK_USER_ID")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8",
    }

    async with httpx.AsyncClient(timeout=20.0) as client:
        if not channel:
            # Open (or find) a DM conversation with the user
            open_resp = await client.post(
                "https://slack.com/api/conversations.open",
                headers=headers,
                json={"users": user_id},
            )
            data = open_resp.json()
            if not data.get("ok"):
                raise SlackError(f"Slack conversations.open failed: {data}")
            channel = (data.get("channel") or {}).get("id")
            if not channel:
                raise SlackError(f"Slack conversations.open missing channel id: {data}")

        post_resp = await client.post(
            "https://slack.com/api/chat.postMessage",
            headers=headers,
            json={"channel": channel, "text": text},
        )
        data = post_resp.json()

    if not data.get("ok"):
        raise SlackError(f"Slack chat.postMessage failed: {data}")

    return {
        "channel": data.get("channel"),
        "ts": data.get("ts"),
        "message": data.get("message"),
    }
