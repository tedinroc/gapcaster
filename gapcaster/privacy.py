"""Keep the promise that nothing leaves the machine: switch off the usage telemetry of libraries GapCaster loads.

OpenVINO's Python package sends an "import" event to Google Analytics the first time `openvino` is imported,
unless the user has opted out: `import openvino` imports `openvino.tools.ovc`, which creates an
`openvino_telemetry` client with the opt-in dialog off, and then a missing consent file counts as consent. The
offline check's packet capture (round R16, docs/eval-protocol.md section 3.9) caught the resulting DNS lookups
for www.google-analytics.com from the GapCaster container.

So, before anything imports openvino, GapCaster declines it the way OpenVINO documents: `opt_in_out --opt_out`
writes "0" as the first line of ~/intel/openvino_telemetry (%LOCALAPPDATA%\\Intel Corporation on Windows), and it
says so once. A user's explicit opt-in ("1") is kept, with a note. GAPCASTER_ALLOW_OPENVINO_TELEMETRY=1 leaves
OpenVINO's own default alone. Hugging Face Hub telemetry is switched off with HF_HUB_DISABLE_TELEMETRY=1 and
DO_NOT_TRACK=1, unless they are already set.
"""
import os
import platform
from pathlib import Path

ALLOW_ENV = "GAPCASTER_ALLOW_OPENVINO_TELEMETRY"


def openvino_consent_file():
    """Where openvino_telemetry keeps the user's choice (OptInChecker.consent_file), or None."""
    if platform.system() == "Windows":
        base = os.environ.get("LOCALAPPDATA")
        return Path(base) / "Intel Corporation" / "openvino_telemetry" if base else None
    return Path.home() / "intel" / "openvino_telemetry"


def _first_line(path):
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError):
        return "unreadable"
    return lines[0].strip() if lines else ""


def decline_telemetry(log=print) -> dict:
    """Switch off Hugging Face Hub and OpenVINO usage telemetry for this process and user; return what was done."""
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    os.environ.setdefault("DO_NOT_TRACK", "1")
    done = {"huggingface_hub": "off" if os.environ["HF_HUB_DISABLE_TELEMETRY"] == "1" else "left on by the user"}
    if os.environ.get(ALLOW_ENV) == "1":
        done["openvino"] = f"left to OpenVINO ({ALLOW_ENV}=1)"
        return done
    path = openvino_consent_file()
    if path is None:
        done["openvino"] = "no consent location"
        return done
    first = _first_line(path)
    if first == "0":
        done["openvino"] = "declined"
    elif first == "1":
        done["openvino"] = "on: the user opted in"
        log("gapcaster: note: OpenVINO usage telemetry is switched on for this user (opt_in_out --opt_in), so OpenVINO "
            "may contact Google Analytics when the network is up. `opt_in_out --opt_out` switches it off.")
    else:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("0\n", encoding="utf-8")          # what `opt_in_out --opt_out` records
            done["openvino"] = "declined now"
            log(f"gapcaster: switched off OpenVINO usage telemetry for this user ({path} = 0, as OpenVINO's "
                f"`opt_in_out --opt_out` does), so nothing is sent off this machine. {ALLOW_ENV}=1 keeps OpenVINO's default.")
        except OSError as e:
            done["openvino"] = f"could not decline: {e}"
            log(f"gapcaster: warning: could not switch off OpenVINO usage telemetry ({e}); run `opt_in_out --opt_out`.")
    return done
