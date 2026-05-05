from __future__ import annotations

from automation.scripts.qq_adapter_runtime import AutomationSendPayload, run_probe, send_message

class DesktopAutomationQQAdapter:
    def probe(self) -> bool:
        return run_probe().success

    def send_message(self, payload):
        runtime_result = send_message(
            AutomationSendPayload(
                recipient_name=payload.recipient_name,
                message_content=payload.message_content,
                attachment_path=payload.attachment_path,
                dry_run=False,
            )
        )
        return runtime_result


def create_adapter() -> DesktopAutomationQQAdapter:
    return DesktopAutomationQQAdapter()
