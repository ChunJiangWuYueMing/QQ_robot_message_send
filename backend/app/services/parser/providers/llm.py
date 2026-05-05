from __future__ import annotations

import json
from urllib import request

from app.services.parser.providers.base import (
    LLMProvider,
    LLMProviderResult,
    ProviderExecutionError,
    ProviderTrace,
)


class StubLLMProvider(LLMProvider):
    def __init__(self, builder, provider_name: str = "stub") -> None:
        self.builder = builder
        self.provider_name = provider_name

    def extract_structured_payload(self, text: str, source_name: str | None = None) -> LLMProviderResult:
        payload = self.builder(text if text.strip() else (source_name or ""))
        payload["warnings"] = list(payload.get("warnings", []))
        payload["warnings"].append("LLM backend not configured; heuristic extraction was used.")
        return LLMProviderResult(
            payload=payload,
            raw_response=json.dumps({"provider": self.provider_name, "mode": "heuristic"}, ensure_ascii=False),
            trace=ProviderTrace(
                provider=self.provider_name,
                status="stub_fallback",
                model="heuristic",
                fallback_provider="heuristic",
            ),
        )


class OpenAICompatibleLLMProvider(LLMProvider):
    def __init__(
        self,
        builder,
        base_url: str,
        model: str,
        api_key: str | None,
        timeout_seconds: int,
    ) -> None:
        self.builder = builder
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds

    def extract_structured_payload(self, text: str, source_name: str | None = None) -> LLMProviderResult:
        if self.base_url.startswith("mock://success"):
            payload = self.builder(text if text.strip() else (source_name or ""))
            payload["warnings"] = list(payload.get("warnings", []))
            payload["warnings"].append("LLM provider executed through mock success backend.")
            return LLMProviderResult(
                payload=payload,
                raw_response=json.dumps({"provider": "mock", "status": "success"}, ensure_ascii=False),
                trace=ProviderTrace(
                    provider="openai_compatible",
                    status="success",
                    model=self.model,
                    timeout_seconds=self.timeout_seconds,
                    metadata={"transport": "mock_success"},
                ),
            )

        if self.base_url.startswith("mock://failure"):
            raise ProviderExecutionError("Mock LLM backend failed")

        endpoint = self.base_url if self.base_url.endswith("/chat/completions") else f"{self.base_url}/chat/completions"
        prompt = (
            "Extract a structured scheduled-message draft as JSON with keys: "
            "title,message_content,planned_at,recipients,risk_flags,warnings. "
            "Recipients must be a list of objects with qq_nickname,remark_name,unique_code."
        )
        body = json.dumps(
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": text if text.strip() else (source_name or "")},
                ],
                "temperature": 0,
            }
        ).encode("utf-8")

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = request.Request(endpoint, data=body, headers=headers, method="POST")
        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except Exception as exc:  # pragma: no cover - exercised by degradation logic
            raise ProviderExecutionError(str(exc)) from exc

        try:
            data = json.loads(raw)
            content = data["choices"][0]["message"]["content"]
            payload = json.loads(content)
        except Exception as exc:  # pragma: no cover - malformed provider response
            raise ProviderExecutionError(f"Malformed LLM response: {exc}") from exc

        return LLMProviderResult(
            payload=payload,
            raw_response=raw,
            trace=ProviderTrace(
                provider="openai_compatible",
                status="success",
                model=self.model,
                timeout_seconds=self.timeout_seconds,
            ),
        )
