import asyncio
import html
import json
import os
import shutil
import time

from cbgram import Client, filters
from cbgram.errors import FloodWait
from cbgram.types import Message

from .. import LOGGER, data, download_dir, encode_dir, owner, sudo_users
from ..utils.database.access_db import db
from ..utils.database.add_user import AddUserToDatabase
from ..utils.display_progress import _get_floodwait_seconds, progress_for_hydrogram
from ..utils.encoding import get_duration, get_media_streams
from ..utils.ffmpeg_builder import sanitize_filename
from ..utils.helper import check_chat
from ..utils.settings import ExtraSettings, RenameMetadataSettings
from ..utils.tasks import start_next_tasks
from ..utils.ui import card, title_only
from ..utils.uploads import upload_worker


def _get_target_media_msg(message: Message):
    if message.reply_to_message and (
        message.reply_to_message.video
        or message.reply_to_message.document
        or message.reply_to_message.audio
    ):
        return message.reply_to_message
    if message.video or message.document or message.audio:
        return message
    return None


def _get_safe_name(msg: Message, fallback: str) -> str:
    media = msg.video or msg.document or msg.audio
    return sanitize_filename(getattr(media, "file_name", None) or fallback)


def _extract_target_user_id(message: Message):
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    parts = (message.text or "").split()
    if len(parts) >= 2 and parts[1].lstrip("-").isdigit():
        return int(parts[1])
    return None


# ── /ping ──────────────────────────────────────────────────────────
@Client.on_message(filters.command("ping"))
async def ping_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    t0 = time.monotonic()
    sent = await message.reply_text(title_only("pinging...", "🏓"))
    ms = (time.monotonic() - t0) * 1000.0
    await sent.edit_text(
        card("pong!", rows=[("latency", f"{ms:.1f} ms"), ("status", "online")], icon="⚡")
    )


# ── /cancel ────────────────────────────────────────────────────────
@Client.on_message(filters.command("cancel"))
async def cancel_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    uid = message.from_user.id
    is_admin = uid in owner or uid in sudo_users

    status_path = os.path.join(download_dir, "status.json")
    cancelled_active = False
    if os.path.exists(status_path):
        try:
            with open(status_path, "r+") as f:
                status_msg = json.load(f)
                if status_msg.get("user") == uid or is_admin:
                    status_msg["running"] = False
                    f.seek(0)
                    f.truncate()
                    json.dump(status_msg, f, indent=2)
                    cancelled_active = True
        except Exception as e:
            LOGGER.warning(f"/cancel status.json error: {e}")

    removed_q = 0
    for item in list(data):
        if is_admin or (getattr(item, "from_user", None) and item.from_user.id == uid):
            try:
                data.remove(item)
                removed_q += 1
            except ValueError:
                pass

    if cancelled_active or removed_q:
        await message.reply_text(
            card(
                "task cancelled",
                rows=[
                    ("active stopped", "yes" if cancelled_active else "no"),
                    ("queue removed", str(removed_q)),
                ],
                icon="🛑",
            )
        )
    else:
        await message.reply_text(title_only("no active task found for you", "ℹ️"))


# ── /encode & /compress ────────────────────────────────────────────
@Client.on_message(filters.command(["encode", "compress"]))
async def encode_compress_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)

    if not _get_target_media_msg(message):
        await message.reply_text(
            card(
                "reply needed",
                rows=[("how to", "reply to a video / document with /encode or /compress")],
                icon="⚠️",
            )
        )
        return

    data.append(message)
    await start_next_tasks()
    if not getattr(message, "_is_active", False):
        pos = data.index(message) + 1
        await message.reply_text(
            card("queued up", rows=[("position", f"#{pos}"), ("item", "your file")], icon="⏳")
        )


# ── /mux & /sub (launch Merge Studio) ──────────────────────────────
@Client.on_message(filters.command(["mux", "sub"]))
async def mux_sub_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    from .merge import merge_command
    await merge_command(client, message)


# ── /watermark & /metadata ─────────────────────────────────────────
@Client.on_message(filters.command("watermark"))
async def watermark_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)
    editable = await message.reply_text(title_only("loading watermark controls...", "⏳"))
    await ExtraSettings(editable, user_id=message.from_user.id)


@Client.on_message(filters.command("metadata"))
async def metadata_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)
    editable = await message.reply_text(title_only("loading metadata editor...", "⏳"))
    await RenameMetadataSettings(editable, user_id=message.from_user.id)


# ── /mediainfo ─────────────────────────────────────────────────────
@Client.on_message(filters.command("mediainfo"))
async def mediainfo_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)

    target = _get_target_media_msg(message)
    if not target:
        await message.reply_text(
            card("reply needed", rows=[("how to", "reply to a media file with /mediainfo")], icon="⚠️")
        )
        return

    status = await message.reply_text(title_only("inspecting media info...", "🔎"))
    work_dir = os.path.join(download_dir, f"mi_{message.id}")
    os.makedirs(work_dir, exist_ok=True)
    local_path = os.path.join(work_dir, _get_safe_name(target, f"media_{message.id}.mkv"))

    try:
        dl = await target.download(
            file_name=local_path,
            progress=progress_for_hydrogram,
            progress_args=("📥 Downloading for MediaInfo", status, time.time()),
        )
        if not dl or not os.path.exists(dl):
            await status.edit_text(title_only("failed to download file", "❌"))
            return

        if shutil.which("mediainfo"):
            cmd = ["mediainfo", dl]
        else:
            cmd = ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", dl]

        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        out, err = await proc.communicate()
        text = (out or err).decode("utf-8", errors="replace").strip() or "No media info available."

        if len(text) <= 3800:
            await status.edit_text(f"<b>📊 MediaInfo</b>\n<pre>{html.escape(text)}</pre>")
        else:
            out_txt = os.path.join(work_dir, f"mediainfo_{message.id}.txt")
            with open(out_txt, "w", encoding="utf-8") as f:
                f.write(text)
            await message.reply_document(out_txt, caption="📊 MediaInfo report")
            await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ MediaInfo error: <code>{html.escape(str(e))}</code>")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


# ── /sample ────────────────────────────────────────────────────────
@Client.on_message(filters.command("sample"))
async def sample_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)

    target = _get_target_media_msg(message)
    if not target:
        await message.reply_text(
            card("reply needed", rows=[("how to", "reply to a video with /sample [seconds]")], icon="⚠️")
        )
        return

    parts = (message.text or "").split()
    sample_sec = 30
    if len(parts) >= 2 and parts[1].isdigit():
        sample_sec = max(5, min(120, int(parts[1])))

    status = await message.reply_text(title_only(f"generating {sample_sec}s sample...", "🎞️"))
    work_dir = os.path.join(download_dir, f"sample_{message.id}")
    os.makedirs(work_dir, exist_ok=True)
    safe_name = _get_safe_name(target, f"video_{message.id}.mkv")
    local_path = os.path.join(work_dir, safe_name)
    stem = os.path.splitext(safe_name)[0]
    out_path = os.path.join(encode_dir, f"{stem}_sample_{sample_sec}s.mkv")
    os.makedirs(encode_dir, exist_ok=True)

    try:
        dl = await target.download(
            file_name=local_path,
            progress=progress_for_hydrogram,
            progress_args=("📥 Downloading for Sample", status, time.time()),
        )
        if not dl or not os.path.exists(dl):
            await status.edit_text(title_only("failed to download file", "❌"))
            return

        total_dur = get_duration(dl) or 0
        start_sec = int(total_dur * 0.25) if total_dur > sample_sec + 10 else 0

        await status.edit_text(title_only(f"cutting {sample_sec}s clip from {start_sec}s...", "✂️"))
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-ss", str(start_sec), "-i", dl, "-t", str(sample_sec),
            "-map", "0:v:0", "-map", "0:a?", "-map", "0:s?",
            "-c", "copy", out_path,
        ]
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE
        )
        _, err = await proc.communicate()
        if proc.returncode != 0 or not os.path.exists(out_path) or os.path.getsize(out_path) == 0:
            await status.edit_text(f"❌ Sample failed: <code>{html.escape((err or b'').decode('utf-8', 'replace')[:400])}</code>")
            return

        await status.edit_text(title_only("uploading sample...", "📤"))
        await upload_worker(out_path, message, status, user_id=message.from_user.id)
    except Exception as e:
        await status.edit_text(f"❌ Sample error: <code>{html.escape(str(e))}</code>")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)
        if os.path.exists(out_path):
            try:
                os.remove(out_path)
            except Exception:
                pass


# ── /ss (screenshots) ──────────────────────────────────────────────
@Client.on_message(filters.command("ss"))
async def screenshots_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)

    target = _get_target_media_msg(message)
    if not target:
        await message.reply_text(
            card("reply needed", rows=[("how to", "reply to a video with /ss [count 1-10]")], icon="⚠️")
        )
        return

    parts = (message.text or "").split()
    count = 4
    if len(parts) >= 2 and parts[1].isdigit():
        count = max(1, min(10, int(parts[1])))

    status = await message.reply_text(title_only(f"capturing {count} screenshots...", "📸"))
    work_dir = os.path.join(download_dir, f"ss_{message.id}")
    os.makedirs(work_dir, exist_ok=True)
    local_path = os.path.join(work_dir, _get_safe_name(target, f"video_{message.id}.mkv"))

    try:
        dl = await target.download(
            file_name=local_path,
            progress=progress_for_hydrogram,
            progress_args=("📥 Downloading for Screenshots", status, time.time()),
        )
        if not dl or not os.path.exists(dl):
            await status.edit_text(title_only("failed to download file", "❌"))
            return

        total_dur = max(1.0, float(get_duration(dl) or 10.0))
        shots = []
        for i in range(1, count + 1):
            ts = total_dur * (i / (count + 1))
            shot_path = os.path.join(work_dir, f"ss_{i}.jpg")
            cmd = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-ss", f"{ts:.2f}", "-i", dl,
                "-frames:v", "1", "-q:v", "2", shot_path,
            ]
            proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
            await proc.communicate()
            if os.path.exists(shot_path) and os.path.getsize(shot_path) > 0:
                shots.append((i, ts, shot_path))

        if not shots:
            await status.edit_text(title_only("no screenshots could be captured", "❌"))
            return

        await status.edit_text(title_only(f"uploading {len(shots)} screenshots...", "📤"))
        for idx, ts, sp in shots:
            try:
                await message.reply_photo(sp, caption=f"📸 Frame #{idx} · {int(ts // 60):02d}:{int(ts % 60):02d}")
            except FloodWait as fw:
                await asyncio.sleep(_get_floodwait_seconds(fw))
                await message.reply_photo(sp, caption=f"📸 Frame #{idx}")
        await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ Screenshot error: <code>{html.escape(str(e))}</code>")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


# ── /extract (lossless audio/subtitle extraction) ──────────────────
@Client.on_message(filters.command("extract"))
async def extract_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)

    target = _get_target_media_msg(message)
    if not target:
        await message.reply_text(
            card("reply needed", rows=[("how to", "reply to a video with /extract [audio|sub|all]")], icon="⚠️")
        )
        return

    parts = (message.text or "").split()
    mode = parts[1].lower() if len(parts) >= 2 else "all"
    if mode not in ("audio", "sub", "subs", "all"):
        mode = "all"

    status = await message.reply_text(title_only("scanning streams for extraction...", "📦"))
    work_dir = os.path.join(download_dir, f"ext_{message.id}")
    os.makedirs(work_dir, exist_ok=True)
    safe_name = _get_safe_name(target, f"video_{message.id}.mkv")
    local_path = os.path.join(work_dir, safe_name)

    try:
        dl = await target.download(
            file_name=local_path,
            progress=progress_for_hydrogram,
            progress_args=("📥 Downloading for Extract", status, time.time()),
        )
        if not dl or not os.path.exists(dl):
            await status.edit_text(title_only("failed to download file", "❌"))
            return

        streams = get_media_streams(dl) or []
        audio_ext_map = {
            "aac": "aac", "opus": "opus", "vorbis": "ogg",
            "mp3": "mp3", "flac": "flac", "ac3": "ac3", "eac3": "eac3",
        }
        sub_ext_map = {
            "subrip": "srt", "srt": "srt", "ass": "ass", "ssa": "ssa",
            "webvtt": "vtt", "mov_text": "srt", "hdmv_pgs_subtitle": "sup",
        }

        extracted = []
        stem = os.path.splitext(safe_name)[0]
        for s in streams:
            ctype = s.get("codec_type")
            codec = (s.get("codec_name") or "").lower()
            idx = s.get("index")
            lang = ((s.get("tags") or {}).get("language") or "und").lower()

            if ctype == "audio" and mode in ("audio", "all"):
                ext = audio_ext_map.get(codec, "mka")
                out_f = os.path.join(work_dir, f"{stem}_a{idx}_{lang}.{ext}")
                cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", dl, "-map", f"0:{idx}", "-c", "copy", out_f]
            elif ctype == "subtitle" and mode in ("sub", "subs", "all"):
                ext = sub_ext_map.get(codec, "mks")
                out_f = os.path.join(work_dir, f"{stem}_s{idx}_{lang}.{ext}")
                cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", dl, "-map", f"0:{idx}", "-c", "copy", out_f]
            else:
                continue

            proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
            await proc.communicate()
            if proc.returncode == 0 and os.path.exists(out_f) and os.path.getsize(out_f) > 0:
                extracted.append((ctype, lang, codec, out_f))

        if not extracted:
            await status.edit_text(title_only("no matching tracks found to extract", "ℹ️"))
            return

        await status.edit_text(title_only(f"uploading {len(extracted)} extracted tracks...", "📤"))
        for ctype, lang, codec, out_f in extracted:
            try:
                await message.reply_document(out_f, caption=f"📦 {ctype.upper()} · {lang} · {codec.upper()}")
            except FloodWait as fw:
                await asyncio.sleep(_get_floodwait_seconds(fw))
                await message.reply_document(out_f, caption=f"📦 {ctype.upper()} · {lang}")
        await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ Extract error: <code>{html.escape(str(e))}</code>")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


# ── /broadcast (Sudo / Owner) ──────────────────────────────────────
@Client.on_message(filters.command("broadcast"))
async def broadcast_command(client: Client, message: Message):
    if not await check_chat(message, chat="Sudo"):
        return

    src = message.reply_to_message
    text_msg = None
    if not src:
        parts = (message.text or "").split(None, 1)
        if len(parts) < 2:
            await message.reply_text(
                card("usage", rows=[("syntax", "reply to a message or use /broadcast [text]")], icon="📢")
            )
            return
        text_msg = parts[1]

    status = await message.reply_text(title_only("starting broadcast...", "📢"))
    user_ids = await db.get_all_user_ids()
    sent, failed = 0, 0
    for uid in user_ids:
        try:
            if src:
                await src.copy(chat_id=uid)
            else:
                await client.send_message(chat_id=uid, text=text_msg)
            sent += 1
        except FloodWait as fw:
            await asyncio.sleep(_get_floodwait_seconds(fw))
            try:
                if src:
                    await src.copy(chat_id=uid)
                else:
                    await client.send_message(chat_id=uid, text=text_msg)
                sent += 1
            except Exception:
                failed += 1
        except Exception:
            failed += 1

    await status.edit_text(
        card(
            "broadcast done",
            rows=[("total users", str(len(user_ids))), ("sent", str(sent)), ("failed", str(failed))],
            icon="📢",
        )
    )


# ── /ban & /unban (Sudo / Owner) ───────────────────────────────────
@Client.on_message(filters.command("ban"))
async def ban_command(client: Client, message: Message):
    if not await check_chat(message, chat="Sudo"):
        return
    uid = _extract_target_user_id(message)
    if not uid:
        await message.reply_text(card("usage", rows=[("syntax", "/ban <user_id> or reply to user")], icon="⚠️"))
        return
    if uid in owner or uid in sudo_users:
        await message.reply_text(title_only("cannot ban owner or sudo user", "🛡️"))
        return
    await db.set_banned(uid, True)
    await message.reply_text(card("user banned", rows=[("user id", str(uid))], icon="🚫"))


@Client.on_message(filters.command("unban"))
async def unban_command(client: Client, message: Message):
    if not await check_chat(message, chat="Sudo"):
        return
    uid = _extract_target_user_id(message)
    if not uid:
        await message.reply_text(card("usage", rows=[("syntax", "/unban <user_id> or reply to user")], icon="⚠️"))
        return
    await db.set_banned(uid, False)
    await message.reply_text(card("user unbanned", rows=[("user id", str(uid))], icon="✅"))
