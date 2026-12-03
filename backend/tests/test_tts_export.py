from pathlib import Path
from types import SimpleNamespace

from backend.pipeline import tts_export


def _run_tts(monkeypatch, tmp_path, *, model=None):
    seen = {}

    class FakeResponse:
        def stream_to_file(self, path):
            Path(path).write_bytes(b"audio")

    class FakeSpeech:
        def create(self, **kwargs):
            seen.update(kwargs)
            return FakeResponse()

    class FakeClient:
        audio = SimpleNamespace(speech=FakeSpeech())

        def close(self):
            seen["closed"] = True

    monkeypatch.setattr(tts_export, "create_openai_client", lambda api_key: FakeClient())
    kwargs = {"model": model} if model is not None else {}
    files = tts_export.generate_tts(
        records=[{"slot": 1, "ok": True, "skipped": False, "text": "Hallo."}],
        api_key="test-key",
        output_dir=tmp_path,
        **kwargs,
    )
    return seen, files


def test_generate_tts_defaults_to_openai_tts_1_hd(monkeypatch, tmp_path):
    seen, files = _run_tts(monkeypatch, tmp_path)

    assert seen["model"] == "openai/tts-1-hd"
    assert seen["voice"] == "alloy"
    assert files[1] == str(tmp_path / "slot_1.mp3")
    assert seen["closed"] is True


def test_generate_tts_accepts_openai_tts_1(monkeypatch, tmp_path):
    seen, _ = _run_tts(monkeypatch, tmp_path, model="openai/tts-1")

    assert seen["model"] == "openai/tts-1"
