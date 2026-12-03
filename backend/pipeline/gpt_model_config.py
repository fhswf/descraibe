"""Shared loader for the configured OpenAI vision model presets."""
from __future__ import annotations

import os
from pathlib import Path


FALLBACK_MODEL_CONFIG = {
    "env": "default",
    "model": "gpt-5-mini-2025-08-07",
    "temperature": 0.2,
    "max_tokens": 1024,
    "detail": "low",
}


def load_available_models(config_path: str) -> list[dict]:
    """Read model presets from a direct YAML file or mounted ConfigMap."""
    try:
        import yaml

        path = Path(config_path)
        if not path.exists():
            print(f"[system_info] GPT config not found: {config_path}")
            return []

        with path.open(encoding="utf-8") as config_file:
            config = yaml.safe_load(config_file) or {}

        data = config.get("data", {}) if isinstance(config, dict) else {}
        embedded = data.get("gpt_config.yaml") if isinstance(data, dict) else None
        if isinstance(embedded, str) and embedded.strip():
            config = yaml.safe_load(embedded) or {}

        entries = config.get("presets", {}) if isinstance(config, dict) else {}
        if not entries and isinstance(config, dict):
            entries = config.get("environments", {})
        if not isinstance(entries, dict):
            print(f"[system_info] Invalid GPT config structure in: {config_path}")
            return []

        models, seen = [], set()
        for entry_name, values in entries.items():
            if not isinstance(values, dict):
                continue
            model = str(values.get("model", "")).strip()
            if not model or model in seen:
                continue
            seen.add(model)
            models.append({
                "env": str(entry_name),
                "model": model,
                "temperature": float(values.get("temperature", 0.2)),
                "max_tokens": int(values.get("max_output_tokens", 1024)),
                "detail": str(values.get("detail", "low")),
            })
        print(f"[system_info] Loaded GPT models from {config_path}: {models}")
        return models
    except Exception as exc:
        print(f"[system_info] Failed to load GPT models from {config_path}: {exc}")
        return []


def config_path() -> str:
    configured = os.environ.get("GPT_CONFIG_PATH", "")
    if configured:
        return configured
    candidates = (
        Path("/app/config/gpt_config.yaml"),
        Path(__file__).resolve().parents[2] / "config" / "gpt_config.yaml",
    )
    return str(next((path for path in candidates if path.exists()), ""))


def available_models() -> list[dict]:
    path = config_path()
    return load_available_models(path) if path else []


def default_model_config() -> dict:
    models = available_models()
    return dict(models[0]) if models else dict(FALLBACK_MODEL_CONFIG)


def default_model() -> str:
    return str(default_model_config()["model"])
