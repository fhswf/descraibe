"""OpenAI vision inference for person attribute extraction."""
from __future__ import annotations

from ..gpt_description import _build_messages, _completion_with_retries, create_openai_client
from ..gpt_model_config import default_model_config
from .attribute_prompt import PROMPT


def generation_config(model_config: dict) -> dict:
    model = str(model_config["model"])
    temperature = float(model_config.get("temperature", 0.2))
    if model.startswith(("o1", "o3")) or "gpt-5" in model:
        temperature = 1.0
    return {
        "temperature": temperature,
        "max_completion_tokens": int(model_config.get("max_tokens", 1024)),
        "detail": str(model_config.get("detail", "low")),
    }


class OpenAIAttributes:
    def __init__(self, model_config: dict | None = None):
        self.model_config = dict(model_config or default_model_config())
        self.generation = generation_config(self.model_config)
        self.client = None

    def __enter__(self):
        self.client = create_openai_client()
        return self

    def predict(self, person_id: int, paths: list[str]) -> str:
        response = _completion_with_retries(
            self.client,
            model=self.model_config["model"],
            messages=_build_messages(
                "", PROMPT, [str(path) for path in paths], detail=self.generation["detail"],
            ),
            temperature=self.generation["temperature"],
            max_completion_tokens=self.generation["max_completion_tokens"],
        )
        return (response.choices[0].message.content or "").strip()

    def __exit__(self, *args):
        if self.client is not None:
            self.client.close()
            self.client = None
