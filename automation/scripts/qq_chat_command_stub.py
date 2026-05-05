from __future__ import annotations

import json
from dataclasses import asdict, dataclass


@dataclass(slots=True)
class ChatCommandIntent:
    command: str
    requires_admin: bool
    backend_endpoint: str
    summary: str


SUPPORTED_COMMANDS = {
    "task create": ChatCommandIntent(
        command="task create",
        requires_admin=False,
        backend_endpoint="/api/tasks",
        summary="Create a draft task from a chat command payload.",
    ),
    "task approve": ChatCommandIntent(
        command="task approve",
        requires_admin=True,
        backend_endpoint="/api/tasks/{id}/approve",
        summary="Approve a task after whitelist validation.",
    ),
    "stats today": ChatCommandIntent(
        command="stats today",
        requires_admin=False,
        backend_endpoint="/api/stats/overview",
        summary="Fetch current day statistics for chat-side reporting.",
    ),
}


def main() -> int:
    payload = {
        "command_prefix": "/qqbot",
        "supported_commands": [asdict(item) for item in SUPPORTED_COMMANDS.values()],
        "status": "reserved-for-phase-two",
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
