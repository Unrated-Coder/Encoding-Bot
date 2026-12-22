import inspect
import logging
import os
import subprocess
import time

LOGGER = logging.getLogger(__name__)


def prepare_fhd_cover(source_path: str, out_dir: str, is_video: bool = False, seek_sec: float = 1.0):
    """
    Generate a crisp 1920x1080 (FHD) JPEG cover image while preserving aspect ratio
    (scales to fill FHD and center-crops cleanly so there is no stretching).
    """
    if not source_path or not os.path.isfile(source_path):
        return None

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"cover_fhd_{int(time.time() * 1000)}.jpg")

    vf = (
        "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,"
        "crop=1920:1080,"
        "setsar=1"
    )

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if is_video:
        cmd.extend(["-ss", str(max(0, float(seek_sec or 0)))])
    cmd.extend([
        "-i", source_path,
        "-frames:v", "1",
        "-vf", vf,
        "-q:v", "2",
        out_path,
    ])

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        if os.path.isfile(out_path) and os.path.getsize(out_path) > 0:
            return out_path
    except subprocess.CalledProcessError as e:
        err = e.stderr.decode("utf-8", errors="ignore").strip() if e.stderr else str(e)
        LOGGER.warning(f"FHD cover generation failed: {err}")
    except Exception as e:
        LOGGER.warning(f"FHD cover generation error: {e}")

    return None


def prepare_thumb_320(cover_path: str, out_dir: str):
    """Create a Telegram-compliant <=320px JPEG thumbnail from an FHD cover image."""
    if not cover_path or not os.path.isfile(cover_path):
        return None

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"thumb_320_{int(time.time() * 1000)}.jpg")

    vf = "scale=320:320:force_original_aspect_ratio=decrease"
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", cover_path,
        "-frames:v", "1",
        "-vf", vf,
        "-q:v", "4",
        out_path,
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        if os.path.isfile(out_path) and os.path.getsize(out_path) > 0:
            return out_path
    except Exception as e:
        LOGGER.warning(f"320px thumbnail generation from cover failed: {e}")

    return None


def get_video_cover_kwarg(reply_video_fn, cover_path: str) -> dict:
    """
    Detect whether the active MTProto client's reply_video() supports Telegram's
    native video_cover/cover parameter and return the matching kwarg dict.
    """
    if not cover_path or not os.path.isfile(cover_path):
        return {}
    try:
        sig = inspect.signature(reply_video_fn)
        params = sig.parameters
        if "video_cover" in params:
            return {"video_cover": cover_path}
        if "cover" in params:
            return {"cover": cover_path}
    except (TypeError, ValueError):
        pass
    return {}
