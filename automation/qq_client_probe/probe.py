from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import psutil


QQ_PROCESS_NAMES = {"qq.exe", "qqnt.exe"}


@dataclass(slots=True)
class QQProbeResult:
    ok: bool
    detected_processes: list[str] = field(default_factory=list)
    pid_list: list[int] = field(default_factory=list)
    qq_install_candidates: list[str] = field(default_factory=list)
    message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def probe_qq_client() -> QQProbeResult:
    detected_processes: list[str] = []
    pid_list: list[int] = []

    for proc in psutil.process_iter(["pid", "name", "exe"]):
      try:
          name = (proc.info.get("name") or "").lower()
      except (psutil.NoSuchProcess, psutil.AccessDenied):
          continue

      if name in QQ_PROCESS_NAMES:
          detected_processes.append(name)
          pid_list.append(proc.info["pid"])

    install_candidates = _find_install_candidates()
    ok = bool(pid_list)
    message = (
        "Detected logged-in QQ client process and automation can proceed to window-level probing."
        if ok
        else "No running QQ process detected. Please log in to desktop QQ before live-send tests."
    )

    return QQProbeResult(
        ok=ok,
        detected_processes=sorted(set(detected_processes)),
        pid_list=pid_list,
        qq_install_candidates=install_candidates,
        message=message,
    )


def _find_install_candidates() -> list[str]:
    candidates = [
        Path(r"C:\Program Files\Tencent\QQNT"),
        Path(r"C:\Program Files (x86)\Tencent\QQ"),
        Path(r"C:\Program Files\Tencent\QQ"),
        Path.home() / "AppData/Local/Tencent/QQNT",
    ]
    return [str(path) for path in candidates if path.exists()]
