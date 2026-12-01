# GapCaster's app image for a host with Intel Arc Pro B70 cards: a reference recipe, written from the build history
# of the tag's image (gapcaster-app:2). A rebuild does NOT give the tag's image ID; see deploy/b70/README.md.
#
# deploy/b70/up.sh builds it from a small context: this file, constraints.txt, pyproject.toml, README.md, LICENSE and
# the gapcaster/ package. By hand, from a clone (Docker with BuildKit):
#
#   ctx=$(mktemp -d) && cp -r pyproject.toml README.md LICENSE gapcaster deploy/b70/Dockerfile deploy/b70/constraints.txt "$ctx"
#   docker build -t gapcaster-app:recipe "$ctx"
#
# The model server is a separate, unmodified image (vllm/vllm-openai-xpu:v0.33.0); this image runs GapCaster itself:
# OpenVINO Whisper on the card, PyTorch Kokoro and the rest on the CPU, talking to the model server over HTTP.

# The tag's image was built on vLLM's v0.26.0 XPU image (Ubuntu 24.04, Python 3.12, oneAPI 2025.3, PyTorch XPU),
# pinned here by digest so a rebuild starts from the same base layers.
FROM vllm/vllm-openai-xpu:v0.26.0@sha256:e2ab50957fc309d3fb110e6331ab8bfb7dd4f0074df41cbbf0bc3c64c8bc0e52

ENV DEBIAN_FRONTEND=noninteractive

# Step 1, as the tag image's first layer (gapcaster-app:1): espeak-ng next to the base image's ffmpeg, then
# `pip install -e ".[intel]"` (OpenVINO GenAI, Kokoro, spaCy, PySceneDetect, Silero VAD). The versions are those of
# constraints.txt (what pip chose on 2 Dec 2026). The base image's PyTorch XPU build is held where it is, so no
# package can replace it with another build.
RUN apt-get update -y \
 && apt-get install -y --no-install-recommends espeak-ng \
 && rm -rf /var/lib/apt/lists/*
COPY constraints.txt /tmp/gc-constraints.txt
COPY pyproject.toml README.md LICENSE /app/
COPY gapcaster /app/gapcaster
RUN /opt/venv/bin/pip list --format=freeze 2>/dev/null | grep -iE '^(torch|torchaudio|torchvision)==' > /tmp/torch-held.txt \
 && cat /tmp/torch-held.txt \
 && /opt/venv/bin/pip install --no-cache-dir -c /tmp/torch-held.txt -c /tmp/gc-constraints.txt -e "/app[intel]" \
      "kokoro==0.9.4" "misaki[en]==0.9.4" "spacy==3.8.18" \
 && /opt/venv/bin/pip list --format=freeze 2>/dev/null > /tmp/after.txt \
 && ! grep -vxFf /tmp/after.txt /tmp/torch-held.txt \
 && rm /tmp/torch-held.txt /tmp/after.txt

# Step 2, the tag image's second layer (gapcaster-app:2), the same command plus the constraints: what a run would
# otherwise fetch at run time: spaCy's small English model (Kokoro's English phonemizer downloads it on first use) and
# the Traditional Chinese phonemizer's dependencies (misaki[zh]: jieba, pypinyin, cn2an; OpenCC).
RUN /opt/venv/bin/pip install --no-cache-dir -c /tmp/gc-constraints.txt \
      "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl" \
      "misaki[zh]==0.9.4" "opencc==1.4.2" \
 && /opt/venv/bin/python3 -c "import spacy, jieba, pypinyin, cn2an, opencc; assert spacy.util.is_package('en_core_web_sm'); print('ok')" \
 && rm /tmp/gc-constraints.txt

# Models are mounted at /models at run time (deploy/b70/up.sh, scripts/demo.sh), not baked in.
ENV HF_HOME=/models/.hf \
    GAPCASTER_OV_WHISPER=/models/whisper-large-v3-turbo-int8-ov

# As in the tag's image: the container idles until a command is given with --entrypoint bash -c "...".
# Every command must first run `source /opt/intel/oneapi/setvars.sh --force`, or the card is not visible.
ENTRYPOINT ["sleep"]
CMD ["infinity"]
