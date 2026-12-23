import asyncio
import html
import math
import os
import re

import httpx

from .encoding import get_duration

GRAPH_API = "https://api.graph.org"
CHANNEL_NAME = "Unrated Coder™"
CHANNEL_URL = "https://t.me/Unrated_Coder"

_TELEGRAPH_TOKEN = None
_SECTION_ICONS = {
    "General": "🗒",
    "Video": "🎞",
    "Audio": "🔊",
    "Text": "💬",
    "Menu": "📚",
    "Image": "🖼",
}


async def download_partial_file(
    client,
    message,
    out_path: str,
    max_bytes: int = 2 * 1024 * 1024,
) -> tuple[str | None, int]:
    """
    Stream at most `max_bytes` from a Telegram media message into `out_path`.
    Uses cbgram/pyrogram `stream_media` with 1 MiB chunk limit so large files
    are never downloaded in full. Returns (path, bytes_written).
    """
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    media = message.video or message.document or message.audio
    file_size = int(getattr(media, "file_size", 0) or 0)

    if file_size and file_size <= max_bytes:
        dl = await message.download(file_name=out_path)
        if dl and os.path.exists(dl):
            return dl, os.path.getsize(dl)
        return None, 0

    limit_chunks = max(1, math.ceil(max_bytes / (1024 * 1024)))
    written = 0
    try:
        with open(out_path, "wb") as f:
            async for chunk in client.stream_media(message, limit=limit_chunks):
                if not chunk:
                    break
                remaining = max_bytes - written
                if remaining <= 0:
                    break
                if len(chunk) > remaining:
                    f.write(chunk[:remaining])
                    written += remaining
                    break
                f.write(chunk)
                written += len(chunk)
    except Exception:
        if written == 0:
            raise

    if written > 0 and os.path.exists(out_path):
        return out_path, written
    return None, 0


def _build_telegraph_nodes(raw_text: str, filename: str) -> list:
    """Convert raw MediaInfo/ffprobe text into Telegraph Node list with section icons."""
    nodes = [
        {"tag": "h3", "children": [f"📌 {filename}"]},
    ]
    raw_text = (raw_text or "").replace("\r\n", "\n").strip()
    if not raw_text:
        nodes.append({"tag": "pre", "children": ["No media info available."]})
        return nodes

    # Split MediaInfo sections separated by blank lines
    blocks = re.split(r"\n\s*\n+", raw_text)
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        header = lines[0].strip()
        base_section = header.split("#")[0].strip()
        if base_section in _SECTION_ICONS and len(lines) > 1:
            icon = _SECTION_ICONS[base_section]
            nodes.append({"tag": "h4", "children": [f"{icon} {header}"]})
            nodes.append({"tag": "pre", "children": ["\n".join(lines[1:])]})
        else:
            nodes.append({"tag": "pre", "children": ["\n".join(lines)]})
    return nodes


async def _get_telegraph_token(http: httpx.AsyncClient) -> str | None:
    global _TELEGRAPH_TOKEN
    if _TELEGRAPH_TOKEN:
        return _TELEGRAPH_TOKEN
    try:
        resp = await http.post(
            f"{GRAPH_API}/createAccount",
            data={
                "short_name": "UnratedCoder",
                "author_name": CHANNEL_NAME,
                "author_url": CHANNEL_URL,
            },
        )
        data = resp.json()
        if data.get("ok") and data.get("result", {}).get("access_token"):
            _TELEGRAPH_TOKEN = data["result"]["access_token"]
            return _TELEGRAPH_TOKEN
    except Exception:
        pass
    return None


async def publish_mediainfo_telegraph(raw_text: str, filename: str) -> str | None:
    """
    Publish formatted MediaInfo to graph.org (Telegraph Instant View) with
    Unrated Coder™ author/channel link. Returns page URL or None on failure.
    """
    import json

    nodes = _build_telegraph_nodes(raw_text, filename)
    try:
        async with httpx.AsyncClient(timeout=12.0) as http:
            token = await _get_telegraph_token(http)
            if not token:
                return None
            resp = await http.post(
                f"{GRAPH_API}/createPage",
                data={
                    "access_token": token,
                    "title": f"MediaInfo · {filename[:48]}",
                    "author_name": CHANNEL_NAME,
                    "author_url": CHANNEL_URL,
                    "content": json.dumps(nodes),
                    "return_content": "false",
                },
            )
            data = resp.json()
            if data.get("ok") and data.get("result", {}).get("url"):
                return data["result"]["url"]
    except Exception:
        pass
    return None


def _playable_duration_from_partial(path: str) -> float:
    """Estimate playable duration in seconds of a partially downloaded video."""
    try:
        dur = float(get_duration(path) or 0)
        return dur if dur > 0 else 0.0
    except Exception:
        return 0.0


async def _extract_frames_from_file(src_path: str, work_dir: str, count: int, span_dur: float) -> list:
    shots = []
    if span_dur <= 0:
        span_dur = 10.0
    for i in range(1, count + 1):
        ts = max(0.2, span_dur * (i / (count + 1)))
        shot_path = os.path.join(work_dir, f"ss_{i}.jpg")
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-ss", f"{ts:.2f}", "-i", src_path,
            "-frames:v", "1", "-q:v", "2", shot_path,
        ]
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL
        )
        await proc.communicate()
        if os.path.exists(shot_path) and os.path.getsize(shot_path) > 0:
            shots.append((i, ts, shot_path))
    return shots


async def capture_screenshots_partial(
    client,
    target,
    local_path: str,
    work_dir: str,
    count: int = 4,
    max_mb: int = 35,
) -> list:
    """
    Avoid downloading an entire multi-GB video for /ss.
    - Small files (<= 20 MB): download normally and capture across full duration.
    - Large files (> 20 MB): stream up to `max_mb` MB (bounded), detect playable
      window, and capture `count` frames cleanly.
    """
    media = target.video or target.document or target.audio
    file_size = int(getattr(media, "file_size", 0) or 0)
    full_dur = float(getattr(media, "duration", 0) or 0)

    if file_size and file_size <= 20 * 1024 * 1024:
        dl = await target.download(file_name=local_path)
        if not dl or not os.path.exists(dl):
            return []
        dur = _playable_duration_from_partial(dl) or full_dur or 10.0
        return await _extract_frames_from_file(dl, work_dir, count, dur)

    target_bytes = min(file_size, max(20, count * 6, max_mb) * 1024 * 1024) if file_size else max_mb * 1024 * 1024
    dl, written = await download_partial_file(client, target, local_path, max_bytes=target_bytes)
    if not dl or written == 0:
        return []

    header_dur = _playable_duration_from_partial(dl) or full_dur or 60.0
    if file_size and file_size > 0:
        ratio = max(0.02, min(0.95, written / file_size))
        span_dur = max(4.0, header_dur * ratio * 0.85)
    else:
        span_dur = max(4.0, min(header_dur, 60.0))

    shots = await _extract_frames_from_file(dl, work_dir, count, span_dur)
    # Fallback: try extracting frames from the very first few seconds if seeking failed
    if not shots:
        shots = await _extract_frames_from_file(dl, work_dir, count, 15.0)
    return shots


async def download_sample_partial(
    client,
    target,
    local_path: str,
    sample_sec: int = 30,
) -> tuple[str | None, int]:
    """
    Bounded partial download for /sample so multi-GB files aren't downloaded in full.
    Uses 30 MB for short files, or bounded head slice (~sample_sec * 1.5 MB, capped at 80 MB).
    """
    media = target.video or target.document or target.audio
    file_size = int(getattr(media, "file_size", 0) or 0)
    cap_bytes = min(max(35, int(sample_sec * 1.5)), 80) * 1024 * 1024

    if file_size and file_size <= cap_bytes:
        dl = await target.download(file_name=local_path)
        if dl and os.path.exists(dl):
            return dl, os.path.getsize(dl)
        return None, 0

    return await download_partial_file(client, target, local_path, max_bytes=cap_bytes)


def build_channel_join_button():
    from .helper import StyledButton
    from cbgram.types import InlineKeyboardMarkup
    return InlineKeyboardMarkup([
        [StyledButton(f"📢 {CHANNEL_NAME} · JOIN", url=CHANNEL_URL, style="primary")]
    ])


def escape_html(s: str) -> str:
    return html.escape(s or "")
