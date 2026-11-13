"""privacy.decline_telemetry: OpenVINO's usage telemetry is declined before openvino is imported, the way
OpenVINO's own `opt_in_out --opt_out` records it, unless the user opted in or asked GapCaster to leave it alone."""
import os

import pytest

from gapcaster import privacy


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(privacy.platform, "system", lambda: "Linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    for k in ("HF_HUB_DISABLE_TELEMETRY", "DO_NOT_TRACK", privacy.ALLOW_ENV):
        monkeypatch.delenv(k, raising=False)
    return tmp_path


def test_no_choice_yet_is_declined_and_said_once(home):
    said = []
    r = privacy.decline_telemetry(log=said.append)
    f = home / "intel" / "openvino_telemetry"
    assert f.read_text() == "0\n" and r["openvino"] == "declined now"
    assert len(said) == 1 and "opt_out" in said[0]
    said.clear()
    assert privacy.decline_telemetry(log=said.append)["openvino"] == "declined" and not said


def test_an_explicit_opt_in_is_kept_with_a_note(home):
    f = home / "intel" / "openvino_telemetry"
    f.parent.mkdir()
    f.write_text("1\n")
    said = []
    assert privacy.decline_telemetry(log=said.append)["openvino"] == "on: the user opted in"
    assert f.read_text() == "1\n" and "Google Analytics" in said[0]


def test_the_escape_hatch_leaves_openvino_alone(home, monkeypatch):
    monkeypatch.setenv(privacy.ALLOW_ENV, "1")
    assert "left to OpenVINO" in privacy.decline_telemetry(log=lambda m: None)["openvino"]
    assert not (home / "intel").exists()


def test_hub_telemetry_is_switched_off_unless_already_set(home, monkeypatch):
    privacy.decline_telemetry(log=lambda m: None)
    assert os.environ["HF_HUB_DISABLE_TELEMETRY"] == "1" and os.environ["DO_NOT_TRACK"] == "1"
    monkeypatch.setenv("HF_HUB_DISABLE_TELEMETRY", "0")
    assert privacy.decline_telemetry(log=lambda m: None)["huggingface_hub"] == "left on by the user"


def test_a_garbled_choice_becomes_an_explicit_decline(home):
    f = home / "intel" / "openvino_telemetry"
    f.parent.mkdir()
    f.write_text("")                     # OpenVINO reads an empty file as declined; make it explicit
    assert privacy.decline_telemetry(log=lambda m: None)["openvino"] == "declined now"
    assert f.read_text() == "0\n"
