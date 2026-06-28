"""Local Ollama model discovery and validation helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

import ollama


DEFAULT_MODEL = "qwen2.5:3b"


@dataclass(frozen=True)
class OllamaStatus:
    """Current local Ollama availability and model selection state."""

    is_running: bool
    installed_models: list[str]
    selected_model: str
    configured_model: str
    warning: str = ""
    error: str = ""

    @property
    def has_models(self) -> bool:
        return bool(self.installed_models)

    @property
    def selected_model_available(self) -> bool:
        return self.selected_model in self.installed_models


def _model_name(model: Any) -> str:
    """Extract a model name from Ollama client responses across versions."""

    if isinstance(model, dict):
        return str(model.get("name") or model.get("model") or "")
    return str(getattr(model, "name", None) or getattr(model, "model", "") or "")


def _extract_model_names(models: Iterable[Any]) -> list[str]:
    names = sorted({name for model in models if (name := _model_name(model))})
    return names


def detect_ollama_status(configured_model: str = DEFAULT_MODEL) -> OllamaStatus:
    """Query local Ollama and choose a safe installed model."""

    try:
        response = ollama.list()
        raw_models = response.get("models", []) if isinstance(response, dict) else getattr(response, "models", [])
        installed_models = _extract_model_names(raw_models)
    except Exception as exc:
        return OllamaStatus(
            is_running=False,
            installed_models=[],
            selected_model="",
            configured_model=configured_model,
            error=f"Ollama is not reachable: {exc}",
        )

    if not installed_models:
        return OllamaStatus(
            is_running=True,
            installed_models=[],
            selected_model="",
            configured_model=configured_model,
            warning="Ollama is running, but no local models are installed.",
        )

    if configured_model in installed_models:
        return OllamaStatus(
            is_running=True,
            installed_models=installed_models,
            selected_model=configured_model,
            configured_model=configured_model,
        )

    selected_model = installed_models[0]
    return OllamaStatus(
        is_running=True,
        installed_models=installed_models,
        selected_model=selected_model,
        configured_model=configured_model,
        warning=(
            f"Configured model '{configured_model}' is not installed. "
            f"Using '{selected_model}' instead."
        ),
    )


def validate_selected_model(model_name: str) -> tuple[bool, str]:
    """Verify Ollama is reachable and the selected model exists."""

    status = detect_ollama_status(model_name)
    if not status.is_running:
        return False, "Ollama is not running. Start Ollama locally, then retry the upload."
    if not status.has_models:
        return False, "No Ollama models are installed. Run `ollama pull llama3`, then retry."
    if model_name not in status.installed_models:
        return False, f"Model '{model_name}' is not installed. Select an installed model and retry."
    return True, ""
