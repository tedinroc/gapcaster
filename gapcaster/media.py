"""ffmpeg helpers. Every function shells out to the ffmpeg/ffprobe on PATH."""
import json
import shutil
import subprocess
from pathlib import Path

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"


def run(args):
    # no terminal input: ffmpeg would put the terminal in raw mode (several at once leave it without
    # echo) and read keystrokes ("q" stops it)
    subprocess.run(args, check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path) -> float:
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    return float(json.loads(out)["format"]["duration"])


def _rate(r) -> float:
    try:
        n, d = str(r).split("/")
        return float(n) / float(d) if float(d) else 0.0
    except ValueError:
        return 0.0


def probe(path) -> dict:
    """Container, duration and start time; the first video stream (cover art excluded) and first audio
    stream (absolute stream index, codec, start time, pixel format, nominal and average frame rate); how
    many of each. cut_args maps the copied streams by that index: "0:v:0" can be the cover art."""
    out = json.loads(subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries",
         "format=duration,start_time,format_name:stream=index,codec_type,codec_name,start_time,pix_fmt,r_frame_rate,"
         "avg_frame_rate:stream_disposition=attached_pic", "-of", "json", str(path)],
        check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout)
    fmt = out["format"]
    info = {"duration": float(fmt.get("duration") or 0), "start": float(fmt.get("start_time") or 0),
            "format": fmt.get("format_name", ""), "n_video": 0, "n_audio": 0}
    for st in out.get("streams", []):
        kind = st.get("codec_type")
        if kind == "video" and (st.get("disposition") or {}).get("attached_pic"):
            continue
        if kind in ("video", "audio"):
            info["n_" + kind] += 1
            if kind not in info:
                info[kind] = {"index": st.get("index"), "codec": st.get("codec_name"),
                              "start": float(st.get("start_time") or 0),
                              "pix_fmt": st.get("pix_fmt"), "fps": _rate(st.get("r_frame_rate")),
                              "avg_fps": _rate(st.get("avg_frame_rate"))}
    return info


# Video that can be copied into clip.mp4 unchanged: 4:2:0 H.264 plays in every browser (the review page),
# from containers that carry presentation timestamps.
COPY_VIDEO, COPY_PIX, COPY_FORMATS = {"h264"}, {"yuv420p", "yuvj420p"}, {"mov", "mp4", "matroska"}
# The audio is always re-encoded exactly as before (AAC 192k). The dialogue map is sensitive to it:
# on the Tears of Steel MP3 track, decoding the MP3 directly found 68 ASR spans (VAD 57), 178.3 s of speech
# and 43 silences; the AAC round trip 73 (VAD 59), 188.8 s and 39 (11/12, B70). The thresholds were tuned on
# the AAC round trip.
AUDIO = ["-c:a", "aac", "-b:a", "192k"]


def cut_args(src, dst, start: float, end: float, info: dict) -> list:
    """ffmpeg arguments for cut(). For the whole file with H.264 video and timestamps from zero, the
    video is copied as is (same frames, no generation loss, no libx264 pass); any other window or codec
    is re-encoded. The audio is re-encoded the same way in both cases."""
    whole = start <= 0.001 and end >= info["duration"] - 0.05
    zero = abs(info["start"]) < 0.001 and all(abs(info[k]["start"]) < 0.001 for k in ("video", "audio") if k in info)
    v = info.get("video") or {}
    # constant frame rate: shot detection counts frames, and a variable-rate file (screen recording,
    # slideshow) keeps its sparse frames when copied; the re-encode makes it constant-rate
    cfr = v.get("fps", 0) > 0 and abs(v.get("avg_fps", 0) - v["fps"]) <= 0.02 * v["fps"]
    plain = (v.get("codec") in COPY_VIDEO and v.get("pix_fmt") in COPY_PIX and cfr
             and bool(COPY_FORMATS & set(info.get("format", "").split(",")))
             and info.get("n_video") == 1 and info.get("n_audio", 0) <= 1      # same streams either way
             and isinstance(v.get("index"), int))
    if whole and zero and plain:
        # map the streams probe() chose by their absolute index: "0:v:0" is the first video stream, which
        # can be attached cover art
        maps = ["-map", f"0:{v['index']}"]
        if isinstance((info.get("audio") or {}).get("index"), int):
            maps += ["-map", f"0:{info['audio']['index']}?"]
        return [FFMPEG, "-v", "error", "-y", "-i", str(src), *maps, "-c:v", "copy", *AUDIO, str(dst)]
    return [FFMPEG, "-v", "error", "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(src),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", *AUDIO, str(dst)]


def cut(src, dst, start: float, end: float):
    """The window [start, end] as a file whose timestamps start at zero (see cut_args)."""
    run(cut_args(src, dst, start, end, probe(src)))


def extract_audio(src, dst, sr: int = 16000):
    run([FFMPEG, "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", str(sr), str(dst)])


def frame(src, t: float, dst, width: int = 768):
    run([FFMPEG, "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1",
         "-vf", f"scale={width}:-2", "-q:v", "3", str(dst)])


def mux_mix(video, ad_wav, dst, duck_db: float = -10.0):
    """Mix the AD track over the programme audio, ducking the programme while AD speaks."""
    filt = (
        "[1:a]aresample=48000,asplit=2[sc][adv];"
        "[0:a]aresample=48000[pgm];"
        "[pgm][sc]sidechaincompress=threshold=0.015:ratio=8:attack=15:release=350:makeup=1[duck];"
        "[adv]volume=1.6[adl];"
        "[duck][adl]amix=inputs=2:duration=first:normalize=0[out]"
    )
    run([FFMPEG, "-v", "error", "-y", "-i", str(video), "-i", str(ad_wav), "-filter_complex", filt,
         "-map", "0:v", "-map", "[out]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(dst)])


def ensure_dir(p) -> Path:
    p = Path(p)
    p.mkdir(parents=True, exist_ok=True)
    return p
