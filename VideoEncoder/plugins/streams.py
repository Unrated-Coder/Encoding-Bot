import asyncio
import os
import shutil
import time

from cbgram import Client, filters
from cbgram.errors import FloodWait, MessageNotModified
from cbgram.types import CallbackQuery, InlineKeyboardMarkup, Message

from .. import LOGGER, download_dir, encode_dir
from ..utils.database.add_user import AddUserToDatabase
from ..utils.display_progress import _get_floodwait_seconds, progress_for_hydrogram
from ..utils.encoding import _read_stderr, extract_ffmpeg_error, get_media_streams
from ..utils.ffmpeg_builder import resolve_language_name, sanitize_filename
from ..utils.helper import StyledButton, check_chat
from ..utils.merge_engine import build_stream_filter_cmd
from ..utils.ui import card, sc, title_only
from ..utils.uploads import upload_worker

# Active per-message stream editing sessions: (chat_id, msg_id) -> session dict
stream_sessions = {}


def _stream_label(stream: dict, prefix: str, num: int) -> str:
    tags = stream.get("tags") or {}
    lang = tags.get("language") or tags.get("LANGUAGE") or ""
    lang_name = resolve_language_name(lang) if lang else ""
    title = (tags.get("title") or tags.get("TITLE") or "").strip()
    codec = (stream.get("codec_name") or "").upper()
    parts = [f"{prefix}{num}"]
    if lang_name:
        parts.append(lang_name)
    elif title:
        parts.append(title[:16])
    if codec:
        parts.append(codec)
    return " · ".join(parts)


def _build_stream_ui(session: dict):
    audio_streams = session["audio_streams"]
    sub_streams = session["sub_streams"]
    keep_audio = session["keep_audio"]
    keep_subs = session["keep_subs"]
    ext = session["ext"]

    rows = [
        ("file", session["filename"]),
        ("audio kept", f"{len(keep_audio)} / {len(audio_streams)}"),
        ("subs kept", f"{len(keep_subs)} / {len(sub_streams)}"),
        ("output ext", ext),
    ]
    text = card(
        "remove / keep tracks",
        rows=rows,
        note="tap any track below to toggle keep (✅) or remove (❌)",
        icon="✂️",
    )

    buttons = []
    for num, s in enumerate(audio_streams, start=1):
        idx = s["index"]
        kept = idx in keep_audio
        mark = "✅" if kept else "❌"
        lbl = f"🔊 {mark} {_stream_label(s, 'A', num)}"
        buttons.append([
            StyledButton(lbl, callback_data=f"st_tog_a_{idx}", style="success" if kept else "danger")
        ])

    for num, s in enumerate(sub_streams, start=1):
        idx = s["index"]
        kept = idx in keep_subs
        mark = "✅" if kept else "❌"
        lbl = f"💬 {mark} {_stream_label(s, 'S', num)}"
        buttons.append([
            StyledButton(lbl, callback_data=f"st_tog_s_{idx}", style="success" if kept else "danger")
        ])

    quick_row_1 = []
    if audio_streams:
        quick_row_1.append(StyledButton("ᴋᴇᴇᴘ ᴀʟʟ ᴀᴜᴅɪᴏ", callback_data="st_all_a", style="primary"))
        quick_row_1.append(StyledButton("ʀᴍᴠ ᴀʟʟ ᴀᴜᴅɪᴏ", callback_data="st_none_a", style="danger"))
    if quick_row_1:
        buttons.append(quick_row_1)

    quick_row_2 = []
    if sub_streams:
        quick_row_2.append(StyledButton("ᴋᴇᴇᴘ ᴀʟʟ ꜱᴜʙꜱ", callback_data="st_all_s", style="primary"))
        quick_row_2.append(StyledButton("ʀᴍᴠ ᴀʟʟ ꜱᴜʙꜱ", callback_data="st_none_s", style="danger"))
    if quick_row_2:
        buttons.append(quick_row_2)

    buttons.append([
        StyledButton(f"ᴇxᴛ: {ext}", callback_data="st_ext", style="primary"),
        StyledButton("▶️ ᴀᴘᴘʟʏ & ᴜᴘʟᴏᴀᴅ", callback_data="st_apply", style="success"),
    ])
    buttons.append([
        StyledButton("✖️ ᴄᴀɴᴄᴇʟ", callback_data="st_cancel", style="danger")
    ])
    return text, InlineKeyboardMarkup(buttons)


@Client.on_message(filters.command(["streams", "rmstream", "rmaudio", "rmsub"]))
async def streams_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)

    target = message.reply_to_message if (message.reply_to_message and (message.reply_to_message.video or message.reply_to_message.document)) else (
        message if (message.video or message.document) else None
    )
    if not target:
        await message.reply_text(
            card("reply needed", rows=[("how to", "reply to a video/document with /streams")], icon="⚠️")
        )
        return

    media = target.video or target.document
    raw_name = getattr(media, "file_name", None) or f"video_{message.id}.mkv"
    safe_name = sanitize_filename(raw_name)

    status_msg = await message.reply_text(card("reading tracks", rows=[("file", safe_name)], icon="🔍"))
    work_dir = os.path.join(download_dir, f"streams_{status_msg.id}")
    os.makedirs(work_dir, exist_ok=True)
    dest_path = os.path.join(work_dir, safe_name)
    c_time = time.time()

    downloaded = None
    last_err = None
    for attempt in range(3):
        try:
            downloaded = await target.download(
                file_name=dest_path,
                progress=progress_for_hydrogram,
                progress_args=("Downloading", status_msg, c_time),
            )
            if downloaded and os.path.isfile(downloaded) and os.path.getsize(downloaded) > 0:
                last_err = None
                break
            last_err = "Downloaded file was empty."
        except FloodWait as e:
            await asyncio.sleep(_get_floodwait_seconds(e))
            last_err = e
        except Exception as e:
            last_err = e
            await asyncio.sleep(min(2 ** attempt, 6))

    if last_err or not downloaded:
        shutil.rmtree(work_dir, ignore_errors=True)
        await status_msg.edit_text(card("download failed", rows=[("reason", str(last_err)[:300])], icon="❌"))
        return

    streams = get_media_streams(downloaded)
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    sub_streams = [s for s in streams if s.get("codec_type") == "subtitle"]

    if not audio_streams and not sub_streams:
        shutil.rmtree(work_dir, ignore_errors=True)
        await status_msg.edit_text(title_only("no audio or subtitle tracks found in this file", "⚠️"))
        return

    session = {
        "user_id": message.from_user.id,
        "filepath": downloaded,
        "work_dir": work_dir,
        "filename": safe_name,
        "audio_streams": audio_streams,
        "sub_streams": sub_streams,
        "keep_audio": {s["index"] for s in audio_streams},
        "keep_subs": {s["index"] for s in sub_streams},
        "ext": "MKV",
        "running": False,
    }
    session_key = (message.chat.id, status_msg.id)
    stream_sessions[session_key] = session

    text, markup = _build_stream_ui(session)
    await status_msg.edit_text(text, reply_markup=markup)


async def _apply_stream_removal(client: Client, status_msg: Message, session: dict, session_key: tuple, user_msg: Message):
    os.makedirs(encode_dir, exist_ok=True)
    input_path = session["filepath"]
    work_dir = session["work_dir"]
    ext = session["ext"].lower()
    stem = os.path.splitext(session["filename"])[0]
    out_name = sanitize_filename(f"{stem}_Edited.{ext}")
    output_path = os.path.join(encode_dir, out_name)

    keep_a = [s["index"] for s in session["audio_streams"] if s["index"] in session["keep_audio"]]
    keep_s = [s["index"] for s in session["sub_streams"] if s["index"] in session["keep_subs"]]
    sub_codecs = {s["index"]: (s.get("codec_name") or "").lower() for s in session["sub_streams"]}

    try:
        await status_msg.edit_text(
            card(
                "removing unselected tracks",
                rows=[
                    ("audio kept", f"{len(keep_a)} / {len(session['audio_streams'])}"),
                    ("subs kept", f"{len(keep_s)} / {len(session['sub_streams'])}"),
                    ("mode", "lossless stream copy"),
                ],
                icon="✂️",
            )
        )
        cmd = build_stream_filter_cmd(
            input_filepath=input_path,
            output_filepath=output_path,
            keep_audio_indices=keep_a,
            keep_sub_indices=keep_s,
            ext=session["ext"],
            sub_codecs_by_idx=sub_codecs,
        )
        LOGGER.info(f"Running stream filter FFmpeg command: {' '.join(cmd)}")
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE
        )
        stderr_lines = []
        drain_task = asyncio.create_task(_read_stderr(proc, stderr_lines))
        await proc.wait()
        await drain_task

        if proc.returncode != 0 or not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
            err = extract_ffmpeg_error(stderr_lines)
            await status_msg.edit_text(card("stream edit failed", rows=[("ffmpeg", err)], icon="❌"))
            return

        await status_msg.edit_text(card("done", rows=[("status", "uploading updated file")], icon="⬆️"))
        link = await upload_worker(output_path, user_msg, status_msg)
        await status_msg.edit_text(
            card(
                "tracks updated successfully",
                rows=[
                    ("file", out_name),
                    ("audio", f"{len(keep_a)} kept"),
                    ("subs", f"{len(keep_s)} kept"),
                    ("link", f"<a href='{link}'>{sc('open file')}</a>", True),
                ],
                icon="✅",
            ),
            disable_web_page_preview=True,
        )
    except Exception as e:
        LOGGER.error(f"Stream removal error: {e}", exc_info=True)
        try:
            await status_msg.edit_text(card("stream edit error", rows=[("reason", str(e)[:400])], icon="❌"))
        except Exception:
            pass
    finally:
        if os.path.isfile(output_path):
            try:
                os.remove(output_path)
            except OSError:
                pass
        if work_dir and os.path.isdir(work_dir):
            shutil.rmtree(work_dir, ignore_errors=True)
        stream_sessions.pop(session_key, None)


@Client.on_callback_query(filters.regex("^st_"))
async def streams_callback_handler(client: Client, cb: CallbackQuery):
    data = cb.data
    session_key = (cb.message.chat.id, cb.message.id)
    session = stream_sessions.get(session_key)

    if not session:
        await cb.answer(sc("session expired. reply with /streams again."), show_alert=True)
        return
    if session["user_id"] != cb.from_user.id:
        await cb.answer(sc("controlled by another user."), show_alert=True)
        return
    if session.get("running"):
        await cb.answer(sc("processing in progress!"), show_alert=True)
        return

    try:
        if data.startswith("st_tog_a_"):
            idx = int(data.split("st_tog_a_", 1)[1])
            if idx in session["keep_audio"]:
                session["keep_audio"].remove(idx)
            else:
                session["keep_audio"].add(idx)
            await cb.answer()
        elif data.startswith("st_tog_s_"):
            idx = int(data.split("st_tog_s_", 1)[1])
            if idx in session["keep_subs"]:
                session["keep_subs"].remove(idx)
            else:
                session["keep_subs"].add(idx)
            await cb.answer()
        elif data == "st_all_a":
            session["keep_audio"] = {s["index"] for s in session["audio_streams"]}
            await cb.answer(sc("all audio tracks selected"))
        elif data == "st_none_a":
            session["keep_audio"].clear()
            await cb.answer(sc("all audio tracks removed"))
        elif data == "st_all_s":
            session["keep_subs"] = {s["index"] for s in session["sub_streams"]}
            await cb.answer(sc("all subtitle tracks selected"))
        elif data == "st_none_s":
            session["keep_subs"].clear()
            await cb.answer(sc("all subtitle tracks removed"))
        elif data == "st_ext":
            session["ext"] = "MP4" if session["ext"] == "MKV" else "MKV"
            await cb.answer(sc(f"output format: {session['ext']}"))
        elif data == "st_cancel":
            work_dir = session.get("work_dir")
            if work_dir and os.path.isdir(work_dir):
                shutil.rmtree(work_dir, ignore_errors=True)
            stream_sessions.pop(session_key, None)
            await cb.answer(sc("cancelled!"))
            await cb.message.edit_text(title_only("track editor cancelled", "🚫"))
            return
        elif data == "st_apply":
            session["running"] = True
            await cb.answer(sc("applying changes..."))

            class _UserCtx:
                def __init__(self, msg, user):
                    self._msg = msg
                    self.from_user = user
                def __getattr__(self, item):
                    return getattr(self._msg, item)

            asyncio.create_task(_apply_stream_removal(client, cb.message, session, session_key, _UserCtx(cb.message, cb.from_user)))
            return

        text, markup = _build_stream_ui(session)
        try:
            await cb.message.edit_text(text, reply_markup=markup)
        except MessageNotModified:
            pass
    except Exception as e:
        LOGGER.error(f"Error in streams_callback_handler: {e}", exc_info=True)
        try:
            await cb.answer(sc(f"error: {str(e)[:120]}"), show_alert=True)
        except Exception:
            pass
