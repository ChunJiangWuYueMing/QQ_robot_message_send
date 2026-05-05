from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

try:
    from pywinauto import Desktop
    from pywinauto import keyboard
except ImportError:  # pragma: no cover - optional dependency at runtime
    Desktop = None
    keyboard = None

import win32clipboard

from automation.qq_client_probe import probe_qq_client


@dataclass(slots=True)
class AutomationSendPayload:
    recipient_name: str
    message_content: str
    attachment_path: str | None = None
    dry_run: bool = True


@dataclass(slots=True)
class AutomationSendResult:
    success: bool
    detail: str
    evidence_path: str | None
    verification_payload: dict[str, Any]

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=2)


@dataclass(slots=True)
class RecipientQuery:
    raw: str
    primary_name: str
    secondary_hint: str | None = None


def run_probe() -> AutomationSendResult:
    probe_result = probe_qq_client()
    return AutomationSendResult(
        success=probe_result.ok,
        detail=probe_result.message,
        evidence_path=None,
        verification_payload=probe_result.to_dict(),
    )


def send_message(payload: AutomationSendPayload) -> AutomationSendResult:
    probe_result = probe_qq_client()
    if not probe_result.ok:
        return AutomationSendResult(
            success=False,
            detail=probe_result.message,
            evidence_path=None,
            verification_payload=probe_result.to_dict(),
        )

    if payload.dry_run:
        return AutomationSendResult(
            success=True,
            detail="Dry-run mode: payload validated and QQ process detected. No message was sent.",
            evidence_path=None,
            verification_payload={
                **probe_result.to_dict(),
                "dry_run": True,
                "recipient_name": payload.recipient_name,
                "attachment_path": payload.attachment_path,
            },
        )

    if Desktop is None:
        return AutomationSendResult(
            success=False,
            detail="pywinauto is not installed. Please install automation requirements before live-send tests.",
            evidence_path=None,
            verification_payload={"dry_run": False},
        )

    return _send_via_desktop_qq(payload, probe_result.to_dict())


def _send_via_desktop_qq(
    payload: AutomationSendPayload,
    probe_payload: dict[str, Any],
) -> AutomationSendResult:
    evidence_dir = Path("automation/runtime_artifacts")
    evidence_dir.mkdir(parents=True, exist_ok=True)
    recipient_query = _parse_recipient_query(payload.recipient_name)

    try:
        desktop = Desktop(backend="uia")
        window = _locate_qq_window(desktop, probe_payload.get("pid_list", []))
        if window is None:
            visible_windows = _collect_window_candidates(desktop)
            return AutomationSendResult(
                success=False,
                detail="QQ window was not found. Keep the desktop client open in the foreground and retry.",
                evidence_path=None,
                verification_payload={**probe_payload, "window_found": False, "visible_windows": visible_windows},
            )

        window.set_focus()
        time.sleep(0.3)

        search = _find_search_input(window)
        if search is not None and not _current_chat_matches(window, recipient_query.primary_name):
            _open_target_contact(window, search, recipient_query)
            time.sleep(1.0)

        send_button = _find_send_button(window)
        if send_button is None:
            return AutomationSendResult(
                success=False,
                detail="Send button was not found in the QQ window.",
                evidence_path=None,
                verification_payload={
                    **probe_payload,
                    "window_found": True,
                    "window_title": _safe_text(window),
                    "window_pid": _safe_pid(window),
                    "recipient_query": recipient_query.raw,
                    "input_found": False,
                    "send_button_found": False,
                },
            )

        _focus_message_input(window, send_button)
        time.sleep(0.3)
        _copy_to_clipboard(payload.message_content)
        if keyboard is None:
            raise RuntimeError("pywinauto keyboard module is unavailable")
        keyboard.send_keys("^v")
        time.sleep(0.4)

        if payload.attachment_path:
            keyboard.send_keys("^v")

        send_button.click_input()
        time.sleep(1.0)
        screenshot_path = evidence_dir / f"qq-send-{int(time.time())}.png"
        window.capture_as_image().save(screenshot_path)

        confirmed = _confirm_message_in_chat(window, payload.message_content)
        if not confirmed:
            return AutomationSendResult(
                success=False,
                detail="QQ window was targeted, but the test text was not observed in chat history after send.",
                evidence_path=str(screenshot_path),
                verification_payload={
                    **probe_payload,
                    "window_found": True,
                    "window_title": _safe_text(window),
                    "window_pid": _safe_pid(window),
                    "recipient_query": recipient_query.raw,
                    "input_found": True,
                    "send_button_found": True,
                    "recipient_name": payload.recipient_name,
                    "attachment_path": payload.attachment_path,
                    "message_confirmed": False,
                },
            )

        return AutomationSendResult(
            success=True,
            detail="Live-send flow executed. Please verify the screenshot evidence for final confirmation.",
            evidence_path=str(screenshot_path),
            verification_payload={
                **probe_payload,
                "window_found": True,
                "window_title": _safe_text(window),
                "window_pid": _safe_pid(window),
                "recipient_query": recipient_query.raw,
                "input_found": True,
                "send_button_found": True,
                "recipient_name": payload.recipient_name,
                "attachment_path": payload.attachment_path,
                "message_confirmed": True,
            },
        )
    except Exception as exc:  # pragma: no cover - desktop automation is environment dependent
        return AutomationSendResult(
            success=False,
            detail=f"Desktop automation failed: {exc}",
            evidence_path=None,
            verification_payload={
                **probe_payload,
                "window_found": True,
                "window_title": _safe_text(window) if "window" in locals() else None,
                "window_pid": _safe_pid(window) if "window" in locals() else None,
            },
        )


def _locate_qq_window(desktop: Any, qq_pid_list: list[int]) -> Any | None:
    preferred_titles = {"QQ", "QQNT"}
    for window in desktop.windows():
        try:
            title = (window.window_text() or "").strip()
            class_name = (window.class_name() or "").strip()
            pid = _safe_pid(window)
            if qq_pid_list and pid not in qq_pid_list:
                continue
            if title in preferred_titles:
                return window
            if "QQ" in title or "QQNT" in title:
                return window
            if class_name in {"TXGuiFoundation", "Chrome_WidgetWin_1"} and title == "QQ":
                return window
        except Exception:
            continue
    return None


def _collect_window_candidates(desktop: Any) -> list[dict[str, str]]:
    candidates: list[dict[str, str]] = []
    for window in desktop.windows():
        try:
            title = (window.window_text() or "").strip()
            class_name = (window.class_name() or "").strip()
            if title or "QQ" in class_name:
                candidates.append({"title": title, "class_name": class_name})
        except Exception:
            continue
    return candidates[:20]


def _safe_pid(window: Any) -> int | None:
    try:
        return getattr(getattr(window, "element_info", None), "process_id", None)
    except Exception:
        return None


def _safe_text(window: Any) -> str:
    try:
        return (window.window_text() or "").strip()
    except Exception:
        return ""


def _find_search_input(window: Any) -> Any | None:
    try:
        edit_controls = window.descendants(control_type="Edit")
    except Exception:
        return None

    for control in edit_controls:
        try:
            title = (control.window_text() or "").strip()
            if "搜索" in title:
                return control
        except Exception:
            continue

    return edit_controls[0] if edit_controls else None


def _find_send_button(window: Any) -> Any | None:
    try:
        buttons = window.descendants(control_type="Button")
    except Exception:
        return None

    for control in buttons:
        try:
            if (control.window_text() or "").strip() == "发送":
                return control
        except Exception:
            continue
    return None


def _parse_recipient_query(value: str) -> RecipientQuery:
    raw = value.strip()
    parts = [item.strip() for item in raw.split("/") if item.strip()]
    if not parts:
        raise RuntimeError("Recipient query is empty.")
    primary = parts[0]
    secondary = parts[1] if len(parts) > 1 else None
    return RecipientQuery(raw=raw, primary_name=primary, secondary_hint=secondary)


def _open_target_contact(window: Any, search_input: Any, query: RecipientQuery) -> None:
    search_input.click_input()
    time.sleep(0.2)
    search_input.type_keys("^a{BACKSPACE}", pause=0.02)
    time.sleep(0.2)
    search_input.type_keys(query.primary_name, with_spaces=True, pause=0.05)
    time.sleep(1.2)

    contact_item = _pick_contact_result(window, query)
    if contact_item is None:
        raise RuntimeError(
            f"No contact candidate matched query '{query.raw}' in the contact section. "
            "This guard prevents selecting group chats, chat logs, or file results."
        )

    contact_item.click_input()
    time.sleep(0.8)


def _pick_contact_result(window: Any, query: RecipientQuery) -> Any | None:
    try:
        items = window.descendants(control_type="ListItem")
    except Exception:
        return None

    candidates: list[tuple[int, Any]] = []
    for item in items:
        try:
            text = (item.window_text() or "").strip()
            rect = item.rectangle()
            if not text or rect.left < 300 or rect.left > 900 or rect.top < 280 or rect.top > 900:
                continue
            score = _score_contact_candidate(text, query)
            if score > 0:
                candidates.append((score, item))
        except Exception:
            continue

    if not candidates:
        return None

    candidates.sort(key=lambda pair: pair[0], reverse=True)
    return candidates[0][1]


def _score_contact_candidate(text: str, query: RecipientQuery) -> int:
    score = 0
    if query.primary_name in text:
        score += 20
    if "联系人" in text:
        score += 50
    if query.secondary_hint and query.secondary_hint in text:
        score += 25
    if "来自群:" in text:
        score += 5
    if "来自群:" not in text and "联系人" in text:
        score += 20
    if "群聊" in text or "聊天记录" in text or "文件" in text or "综合搜索" in text:
        score -= 100
    return score


def _focus_message_input(window: Any, send_button: Any) -> None:
    try:
        button_rect = send_button.rectangle()
        x = max(button_rect.left - 520, 620)
        y = max(button_rect.top - 110, 1085)
        window.click_input(coords=(x - window.rectangle().left, y - window.rectangle().top))
        return
    except Exception:
        pass

    try:
        button_rect = send_button.rectangle()
        target_x = button_rect.left - 260
        target_y = button_rect.top - 70
        window.click_input(coords=(target_x - window.rectangle().left, target_y - window.rectangle().top))
    except Exception:
        send_button.click_input()


def _current_chat_matches(window: Any, recipient_name: str) -> bool:
    try:
        candidates = window.descendants(control_type="Text")
    except Exception:
        return False

    for control in candidates:
        try:
            text = (control.window_text() or "").strip()
            rect = control.rectangle()
            if (
                text == recipient_name
                and 520 <= rect.left <= 700
                and 150 <= rect.top <= 260
            ):
                return True
        except Exception:
            continue
    return False


def _confirm_message_in_chat(window: Any, message_content: str) -> bool:
    try:
        descendants = window.descendants(control_type="Text")
    except Exception:
        return False

    for control in descendants:
        try:
            text = (control.window_text() or "").strip()
            if message_content and message_content in text:
                return True
        except Exception:
            continue
    return False


def _copy_to_clipboard(text: str) -> None:
    win32clipboard.OpenClipboard()
    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardText(text)
    finally:
        win32clipboard.CloseClipboard()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Executor B QQ desktop automation runtime.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("probe", help="Probe the local QQ client process and environment.")

    send_parser = subparsers.add_parser("send", help="Send or dry-run a QQ message.")
    send_parser.add_argument("--recipient", required=True, help="QQ nickname or remark name to target.")
    send_parser.add_argument("--message", required=True, help="Text content to send.")
    send_parser.add_argument("--attachment", default=None, help="Optional local image path.")
    send_parser.add_argument("--live", action="store_true", help="Actually send to QQ instead of dry-run.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "probe":
        result = run_probe()
    else:
        result = send_message(
            AutomationSendPayload(
                recipient_name=args.recipient,
                message_content=args.message,
                attachment_path=args.attachment,
                dry_run=not args.live,
            )
        )

    print(result.to_json())
    return 0 if result.success else 1


if __name__ == "__main__":
    raise SystemExit(main())
