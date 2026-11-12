"""Models are read from the local Hugging Face cache. The Hub is contacted only to fetch a file
that is not cached yet (the first run), never to check for updates. Used for the Intel path
(PyTorch Kokoro, OpenVINO Whisper) and mlx-whisper; mlx-audio and mlx-vlm keep their own loaders."""
import os


def _missing():
    try:
        from huggingface_hub.errors import LocalEntryNotFoundError
    except ImportError:  # older huggingface_hub
        from huggingface_hub.utils import LocalEntryNotFoundError
    return LocalEntryNotFoundError


def local(repo_or_path: str, filename: str | None = None, log=print) -> str:
    """Local path of a cached repo snapshot (filename None) or of one file in it.
    A path that already exists on disk is returned unchanged."""
    path = os.path.expanduser(repo_or_path)
    if os.path.exists(path):
        return os.path.join(path, filename) if filename else path
    from huggingface_hub import hf_hub_download, snapshot_download

    def get(**kw):
        if filename is None:
            return snapshot_download(repo_or_path, **kw)
        return hf_hub_download(repo_or_path, filename, **kw)

    try:
        return get(local_files_only=True)
    except _missing():
        log(f"{repo_or_path}{'/' + filename if filename else ''} is not in the local cache; downloading it once")
        return get()
