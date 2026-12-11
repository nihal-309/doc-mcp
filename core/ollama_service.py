from collections.abc import Mapping, Sequence
from typing import Any
from ollama import AsyncClient, ChatResponse
from core.llm import ModelReply, ToolCall


class OllamaService:
    def __init__(self, model: str, host: str) -> None:
        self._model = model
        self._client = AsyncClient(host=host)

    async def __aenter__(self) -> "OllamaService":
        await self._client.__aenter__()
        return self

    async def __aexit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        await self._client.__aexit__(exc_type, exc_value, traceback)

    async def verify_model(self) -> None:
        response = await self._client.list()
        available_models = {model.model.casefold(): model.model for model in response.models}
        resolved_model = available_models.get(self._model.casefold())
        if resolved_model is None:
            installed_models = ", ".join(sorted(model.model for model in response.models))
            raise RuntimeError(
                f"Ollama model '{self._model}' is not installed. "
                f"Install it with: ollama pull {self._model}. "
                f"Installed models: {installed_models or '(none)'}"
            )
        self._model = resolved_model

    @staticmethod
    def _to_ollama(messages):
        out = []
        for m in messages:
            if m["role"] == "assistant":
                msg = {"role": "assistant", "content": m.get("content") or ""}
                if m.get("tool_calls"):
                    msg["tool_calls"] = [
                        {"function": {"name": c["name"], "arguments": c["args"]}}
                        for c in m["tool_calls"]
                    ]
                out.append(msg)
            elif m["role"] == "tool":
                out.append({"role": "tool", "tool_name": m["name"], "content": m["content"]})
            else:
                out.append({"role": m["role"], "content": m["content"]})
        return out

    async def chat(self, messages, tools) -> ModelReply:
        response = await self._client.chat(
            model=self._model,
            messages=self._to_ollama(messages),
            tools=tools,
            stream=False,
        )
        if not isinstance(response, ChatResponse):
            raise TypeError("Ollama returned a streaming response unexpectedly")
        msg = response.message
        calls = [
            ToolCall(name=c.function.name, args=dict(c.function.arguments))
            for c in (msg.tool_calls or [])
        ]
        return ModelReply(text=msg.content or "", tool_calls=calls)
