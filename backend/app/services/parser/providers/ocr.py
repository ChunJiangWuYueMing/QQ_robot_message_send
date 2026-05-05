from __future__ import annotations

from app.services.parser.providers.base import OCRProvider, OCRProviderResult, ProviderTrace


class StubOCRProvider(OCRProvider):
    def extract_text(self, filename: str, raw_bytes: bytes) -> OCRProviderResult:
        decoded = ""
        try:
            decoded = raw_bytes.decode("utf-8")
        except Exception:
            decoded = ""

        text = decoded.strip() or f"[OCR placeholder] {filename}"
        metadata = {}
        if not decoded.strip():
            metadata["warning"] = "OCR backend not configured; filename placeholder was used."

        return OCRProviderResult(
            text=text,
            raw_response=decoded or None,
            trace=ProviderTrace(
                provider="stub",
                status="stub_fallback",
                fallback_provider="heuristic",
                metadata=metadata,
            ),
        )


class RawTextOCRProvider(OCRProvider):
    def __init__(self, provider_name: str = "raw_text") -> None:
        self.provider_name = provider_name

    def extract_text(self, filename: str, raw_bytes: bytes) -> OCRProviderResult:
        text = raw_bytes.decode("utf-8", errors="ignore").strip() or f"[OCR:{self.provider_name}] {filename}"
        return OCRProviderResult(
            text=text,
            raw_response=text,
            trace=ProviderTrace(provider=self.provider_name, status="success"),
        )
