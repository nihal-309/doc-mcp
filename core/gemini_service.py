import asyncio
import os
from typing import Any

from google import genai
from google.genai import errors, types

from core.llm import ModelReply, ToolCall


class GeminiService:
    def __init__(self, model: str):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing from .env")
        self.model = model
        self.client = genai.Client(api_key=api_key)

    async def verify_model(self) -> None:
        response = await self.client.aio.models.generate_content(
            model=self.model, contents="Reply with OK"
        )
        if not response.text:
            raise RuntimeError("Gemini API verification failed")

    def _tools(self, tools: list[dict[str, Any]]):
        declarations = [
            types.FunctionDeclaration(
                name=t["function"]["name"],
                description=t["function"]["description"],
                parameters_json_schema=t["function"]["parameters"],
            )
            for t in tools
        ]
        return [types.Tool(function_declarations=declarations)] if declarations else None

    def _contents(self, messages: list[dict[str, Any]]) -> list[types.Content]:
        contents: list[types.Content] = []
        tool_parts: list[types.Part] = []

        def flush() -> None:
            if tool_parts:
                contents.append(types.Content(role="user", parts=list(tool_parts)))
                tool_parts.clear()

        for m in messages:
            role = m["role"]
            if role == "tool":
                tool_parts.append(
                    types.Part.from_function_response(
                        name=m["name"], response={"result": m["content"]}
                    )
                )
                continue
            flush()
            if role == "user":
                contents.append(
                    types.Content(role="user", parts=[types.Part.from_text(text=m["content"])])
                )
            elif role == "assistant":
                if m.get("raw") is not None:
                    contents.append(m["raw"])  # keep Gemini's own message untouched
                else:
                    contents.append(
                        types.Content(
                            role="model",
                            parts=[types.Part.from_text(text=m.get("content") or "")],
                        )
                    )
        flush()
        return contents

    async def chat(self, messages, tools) -> ModelReply:
        config = types.GenerateContentConfig(
            tools=self._tools(tools),
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        contents = self._contents(messages)

        for attempt in range(5):
            try:
                response = await self.client.aio.models.generate_content(
                    model=self.model, contents=contents, config=config
                )
                break
            except errors.APIError as e:
                if getattr(e, "code", None) == 429 and attempt < 4:
                    await asyncio.sleep(5 * 2**attempt)  # free-tier rate limit
                    continue
                raise

        content = response.candidates[0].content if response.candidates else None
        parts = (content.parts or []) if content else []
        text = "".join(
            p.text for p in parts if getattr(p, "text", None) and not getattr(p, "thought", False)
        )
        calls = [
            ToolCall(name=fc.name, args=dict(fc.args or {}))
            for fc in (response.function_calls or [])
        ]
        return ModelReply(text=text, tool_calls=calls, raw=content)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        await self.client.aio.aclose()
