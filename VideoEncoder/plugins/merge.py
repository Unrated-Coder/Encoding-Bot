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
from ..utils.encoding import _read_stderr, extract_ffmpeg_error, get_duration, get_media_streams, get_width_height
from ..utils.ffmpeg_builder import sanitize_filename
from ..utils.helper import StyledButton, check_chat
from ..utils.merge_engine import (
    build_concat_list_file,
    build_mux_merge_cmd,
    build_video_concat_copy_cmd,
    build_video_concat_reencode_cmd,
    detect_media_kind,
    make_merge_output_name,
)
from ..utils.ui import card, sc, title_only
from ..utils.uploads import upload_worker

# Active per-user merge sessions: (chat_id, user_id) -> session dict
merge_sessions = {}

_MODE_LABELS = {
    "v2v": "Video + Video",
    "v2a": "Video + Multi Audio",
    "v2s": "Video + Custom Sub",
    "combo": "All-in-One Combo",
}


def _new_session(mode: str = "combo") -> dict:
    return {
        "mode": mode,
        "videos": [],      # list of {"message": Message, "name": str, "size": int}
        "audios": [],
        "subs": [],
        "keep_orig_audio": True,
        "keep_orig_subs": True,
        "hardsub": False,
        "ext": "MKV",
        "running": False,
        "proc": None,
        "panel_msg_id": None,
    }


def _extract_file_info(message: Message):
    media = message.video or message.audio or message.document or message.voice
    if not media:
        return None
    name = getattr(media, "file_name", None)
    mime = getattr(media, "mime_type", "") or ""
    if not name:
        if message.audio or message.voice:
            name = f"audio_{message.id}.m4a"
        elif message.video:
            name = f"video_{message.id}.mp4"
        else:
            name = f"file_{message.id}"
    kind = detect_media_kind(name, mime)
    if message.audio or message.voice:
        kind = "audio"
    elif message.video and kind == "unknown":
        kind = "video"
    if kind == "unknown":
        return None
    return {
        "message": message,
        "name": sanitize_filename(name),
        "size": getattr(media, "file_size", 0) or 0,
        "kind": kind,
    }


def _build_merge_ui(session: dict):
    mode = session["mode"]
    v_cnt = len(session["videos"])
    a_cnt = len(session["audios"])
    s_cnt = len(session["subs"])

    rows = [
        ("mode", _MODE_LABELS.get(mode, mode)),
        ("videos", f"{v_cnt} queued"),
        ("audios", f"{a_cnt} queued"),
        ("subtitles", f"{s_cnt} queued"),
        ("output ext", session["ext"]),
    ]
    if mode in ("v2a", "combo"):
        rows.append(("orig audio", "KEEP" if session["keep_orig_audio"] else "REPLACE"))
    if mode in ("v2s", "combo"):
        rows.append(("sub mode", "HARDSUB" if session["hardsub"] else "SOFTSUB"))

    hint = {
        "v2v": "send 2+ videos in order, then tap Start Merge",
        "v2a": "send 1 video + 1+ audio files, then tap Start Merge",
        "v2s": "send 1 video + 1+ subtitle files (.srt/.ass/.vtt), then tap Start Merge",
        "combo": "send 1 video + any audio & subtitle files, then tap Start Merge",
    }.get(mode, "send your files, then tap Start Merge")

    text = card("merge studio", rows=rows, note=hint, icon="🔀")

    buttons = [
        [
            StyledButton("ᴠɪᴅᴇᴏ + ᴠɪᴅᴇᴏ", callback_data="m_mode_v2v", style="success" if mode == "v2v" else "primary"),
            StyledButton("ᴠɪᴅᴇᴏ + ᴀᴜᴅɪᴏ", callback_data="m_mode_v2a", style="success" if mode == "v2a" else "primary"),
        ],
        [
            StyledButton("ᴠɪᴅᴇᴏ + ꜱᴜʙ", callback_data="m_mode_v2s", style="success" if mode == "v2s" else "primary"),
            StyledButton("ᴀʟʟ-ɪɴ-ᴏɴᴇ", callback_data="m_mode_combo", style="success" if mode == "combo" else "primary"),
        ],
        [
            StyledButton(f"ᴇxᴛ: {session['ext']}", callback_data="m_toggle_ext", style="primary"),
            StyledButton(
                f"ᴏʀɪɢ ᴀᴜᴅɪᴏ: {'ᴋᴇᴇᴘ' if session['keep_orig_audio'] else 'ʀᴇᴘʟᴀᴄᴇ'}",
                callback_data="m_toggle_orig_a",
                style="primary",
            ),
        ],
        [
            StyledButton(
                f"ꜱᴜʙ: {'ʜᴀʀᴅꜱᴜʙ' if session['hardsub'] else 'ꜱᴏꜰᴛꜱᴜʙ'}",
                callback_data="m_toggle_hardsub",
                style="primary",
            ),
            StyledButton("ᴄʟᴇᴀʀ ǫᴜᴇᴜᴇ", callback_data="m_clear", style="danger"),
        ],
        [
            StyledButton("▶️ ꜱᴛᴀʀᴛ ᴍᴇʀɢᴇ", callback_data="m_start", style="success"),
            StyledButton("✖️ ᴄᴀɴᴄᴇʟ", callback_data="m_cancel", style="danger"),
        ],
    ]
    return text, InlineKeyboardMarkup(buttons)


def _append_item_to_session(session: dict, info: dict) -> str:
    kind = info["kind"]
    if kind == "video":
        session["videos"].append(info)
        return f"video #{len(session['videos'])}"
    if kind == "audio":
        session["audios"].append(info)
        return f"audio #{len(session['audios'])}"
    if kind == "subtitle":
        session["subs"].append(info)
        return f"subtitle #{len(session['subs'])}"
    return "item"


@Client.on_message(filters.command(["merge"]))
async def merge_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)

    key = (message.chat.id, message.from_user.id)
    session = merge_sessions.get(key)
    if session and session.get("running"):
        await message.reply_text(title_only("a merge task is already running", "⏳"))
        return

    if not session:
        session = _new_session("combo")
        merge_sessions[key] = session

    # If replying to a media file when running /merge, queue it right away
    if message.reply_to_message:
        info = _extract_file_info(message.reply_to_message)
        if info:
            _append_item_to_session(session, info)

    text, markup = _build_merge_ui(session)
    sent = await message.reply_text(text, reply_markup=markup)
    session["panel_msg_id"] = sent.id


@Client.on_message(filters.command(["add"]))
async def merge_add_command(client: Client, message: Message):
    if not await check_chat(message, chat="Both"):
        return
    await AddUserToDatabase(client, message)

    key = (message.chat.id, message.from_user.id)
    session = merge_sessions.get(key)
    if not session:
        session = _new_session("combo")
        merge_sessions[key] = session

    target = message.reply_to_message if message.reply_to_message else message
    info = _extract_file_info(target)
    if not info:
        await message.reply_text(card("no valid media found", rows=[("reply to", "video, audio, or subtitle file")], icon="⚠️"))
        return

    label = _append_item_to_session(session, info)
    text, markup = _build_merge_ui(session)
    await message.reply_text(card(f"added {label}", rows=[("file", info["name"])], icon="➕"))
    panel_id = session.get("panel_msg_id")
    if panel_id:
        try:
            await client.edit_message_text(message.chat.id, panel_id, text, reply_markup=markup)
        except Exception:
            sent = await message.reply_text(text, reply_markup=markup)
            session["panel_msg_id"] = sent.id
    else:
        sent = await message.reply_text(text, reply_markup=markup)
        session["panel_msg_id"] = sent.id


@Client.on_message(
    filters.private & (filters.video | filters.audio | filters.document | filters.voice) & ~filters.command([]),
    group=1,
)
async def merge_media_collector(client: Client, message: Message):
    if not message.from_user or not await check_chat(message, chat='Both'):
        return
    key = (message.chat.id, message.from_user.id)
    session = merge_sessions.get(key)
    if not session or session.get("running"):
        return

    info = _extract_file_info(message)
    if not info:
        return

    label = _append_item_to_session(session, info)
    text, markup = _build_merge_ui(session)
    await message.reply_text(card(f"added {label}", rows=[("file", info["name"])], icon="➕"))
    panel_id = session.get("panel_msg_id")
    if panel_id:
        try:
            await client.edit_message_text(message.chat.id, panel_id, text, reply_markup=markup)
        except Exception:
            sent = await message.reply_text(text, reply_markup=markup)
            session["panel_msg_id"] = sent.id


async def _download_item(info: dict, dest_dir: str, status_msg: Message, label: str) -> str:
    os.makedirs(dest_dir, exist_ok=True)
    safe_name = sanitize_filename(info["name"])
    dest_path = os.path.join(dest_dir, safe_name)
    c_time = time.time()
    msg_obj = info["message"]

    last_err = None
    for attempt in range(3):
        try:
            path = await msg_obj.download(
                file_name=dest_path,
                progress=progress_for_hydrogram,
                progress_args=(f"Downloading {label}", status_msg, c_time),
            )
            if path and os.path.isfile(path) and os.path.getsize(path) > 0:
                return path
            last_err = "Downloaded file was empty."
        except FloodWait as e:
            await asyncio.sleep(_get_floodwait_seconds(e))
            last_err = e
        except Exception as e:
            last_err = e
            LOGGER.warning(f"Merge download failed ({label}, attempt {attempt + 1}/3): {e}")
            await asyncio.sleep(min(2 ** attempt, 6))
    raise RuntimeError(f"Failed to download {info['name']}: {last_err}")


async def _run_merge_ffmpeg(cmd: list, session: dict, status_msg: Message):
    LOGGER.info(f"Running merge FFmpeg command: {' '.join(cmd)}")
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE
    )
    session["proc"] = proc
    stderr_lines = []
    drain_task = asyncio.create_task(_read_stderr(proc, stderr_lines))
    await proc.wait()
    await drain_task
    return proc.returncode, stderr_lines


async def _execute_merge_task(client: Client, status_msg: Message, session: dict, session_key: tuple, user_msg: Message):
    work_dir = os.path.join(download_dir, f"merge_{status_msg.id}")
    os.makedirs(work_dir, exist_ok=True)
    os.makedirs(encode_dir, exist_ok=True)
    output_path = None

    try:
        mode = session["mode"]
        videos_meta = list(session["videos"])
        audios_meta = list(session["audios"])
        subs_meta = list(session["subs"])

        # Download videos
        video_paths = []
        for idx, info in enumerate(videos_meta, start=1):
            await status_msg.edit_text(card("downloading for merge", rows=[("item", f"Video {idx}/{len(videos_meta)}"), ("file", info["name"])], icon="⬇️"))
            video_paths.append(await _download_item(info, os.path.join(work_dir, f"v{idx}"), status_msg, f"V{idx}"))

        # Download extra audio tracks
        audio_paths = []
        for idx, info in enumerate(audios_meta, start=1):
            await status_msg.edit_text(card("downloading for merge", rows=[("item", f"Audio {idx}/{len(audios_meta)}"), ("file", info["name"])], icon="⬇️"))
            audio_paths.append(await _download_item(info, os.path.join(work_dir, f"a{idx}"), status_msg, f"A{idx}"))

        # Download subtitle files
        sub_paths = []
        for idx, info in enumerate(subs_meta, start=1):
            await status_msg.edit_text(card("downloading for merge", rows=[("item", f"Sub {idx}/{len(subs_meta)}"), ("file", info["name"])], icon="⬇️"))
            sub_paths.append(await _download_item(info, os.path.join(work_dir, f"s{idx}"), status_msg, f"S{idx}"))

        ext = session["ext"].lower()
        out_name = make_merge_output_name(videos_meta[0]["name"], mode, ext=ext)
        output_path = os.path.join(encode_dir, out_name)
        progress_file = os.path.join(work_dir, "merge_progress.txt")

        await status_msg.edit_text(card("merging media", rows=[("mode", _MODE_LABELS.get(mode, mode)), ("output", out_name)], icon="🔀"))

        if mode == "v2v":
            list_path = build_concat_list_file(video_paths, os.path.join(work_dir, "concat.txt"))
            cmd_copy = build_video_concat_copy_cmd(list_path, output_path, progress_file=progress_file)
            rc, stderr_lines = await _run_merge_ffmpeg(cmd_copy, session, status_msg)

            if rc != 0 or not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
                LOGGER.warning("Concat stream copy failed; falling back to re-encode concat...")
                if os.path.isfile(output_path):
                    os.remove(output_path)
                w, h = get_width_height(video_paths[0])
                has_audio_flags = []
                for vp in video_paths:
                    sts = get_media_streams(vp)
                    has_audio_flags.append(any(s.get("codec_type") == "audio" for s in sts))
                cmd_re = build_video_concat_reencode_cmd(
                    video_paths, output_path, width=w, height=h,
                    has_audio_flags=has_audio_flags, progress_file=progress_file
                )
                rc, stderr_lines = await _run_merge_ffmpeg(cmd_re, session, status_msg)
        else:
            cmd_mux = build_mux_merge_cmd(
                base_video=video_paths[0],
                audio_files=audio_paths if mode in ("v2a", "combo") else [],
                sub_files=sub_paths if mode in ("v2s", "combo") else [],
                output_filepath=output_path,
                keep_original_audio=session["keep_orig_audio"],
                keep_original_subs=session["keep_orig_subs"],
                hardsub=session["hardsub"],
                ext=session["ext"],
                progress_file=progress_file,
            )
            rc, stderr_lines = await _run_merge_ffmpeg(cmd_mux, session, status_msg)

        if rc != 0 or not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
            err = extract_ffmpeg_error(stderr_lines)
            LOGGER.error(f"Merge failed (code {rc}): {err}")
            await status_msg.edit_text(card("merge failed", rows=[("ffmpeg", err)], icon="❌"))
            return

        await status_msg.edit_text(card("merge complete", rows=[("status", "uploading merged file")], icon="⬆️"))
        link = await upload_worker(output_path, user_msg, status_msg)
        await status_msg.edit_text(
            card(
                "merged successfully",
                rows=[
                    ("file", os.path.basename(output_path)),
                    ("link", f"<a href='{link}'>{sc('open file')}</a>", True),
                ],
                icon="✅",
            ),
            disable_web_page_preview=True,
        )
    except Exception as e:
        LOGGER.error(f"Merge task error: {e}", exc_info=True)
        try:
            await status_msg.edit_text(card("merge error", rows=[("reason", str(e)[:400])], icon="❌"))
        except Exception:
            pass
    finally:
        if output_path and os.path.isfile(output_path):
            try:
                os.remove(output_path)
            except OSError:
                pass
        if os.path.isdir(work_dir):
            shutil.rmtree(work_dir, ignore_errors=True)
        merge_sessions.pop(session_key, None)


@Client.on_callback_query(filters.regex("^m_"))
async def merge_callback_handler(client: Client, cb: CallbackQuery):
    if not cb.message or not cb.from_user:
        return
    _auth_msg = type('_AuthMsg', (), {'chat': cb.message.chat, 'from_user': cb.from_user})()
    if not await check_chat(_auth_msg, chat='Both'):
        await cb.answer('Not authorized.', show_alert=True)
        return
    data = cb.data
    key = (cb.message.chat.id, cb.from_user.id)
    session = merge_sessions.get(key)

    if not session:
        await cb.answer(sc("no active merge session. send /merge to start."), show_alert=True)
        return
    if session.get("running") and data != "m_cancel":
        await cb.answer(sc("merge is currently running!"), show_alert=True)
        return

    try:
        if data.startswith("m_mode_"):
            session["mode"] = data.split("m_mode_", 1)[1]
            await cb.answer(sc(f"mode set to {_MODE_LABELS.get(session['mode'], session['mode'])}"))
        elif data == "m_toggle_ext":
            session["ext"] = "MP4" if session["ext"] == "MKV" else "MKV"
            await cb.answer(sc(f"output format: {session['ext']}"))
        elif data == "m_toggle_orig_a":
            session["keep_orig_audio"] = not session["keep_orig_audio"]
            await cb.answer(sc("keeping original audio" if session["keep_orig_audio"] else "replacing original audio"))
        elif data == "m_toggle_hardsub":
            session["hardsub"] = not session["hardsub"]
            await cb.answer(sc("hardsub enabled" if session["hardsub"] else "softsub enabled"))
        elif data == "m_clear":
            session["videos"].clear()
            session["audios"].clear()
            session["subs"].clear()
            await cb.answer(sc("merge queue cleared!"))
        elif data == "m_cancel":
            proc = session.get("proc")
            if proc:
                try:
                    proc.kill()
                except Exception:
                    pass
            merge_sessions.pop(key, None)
            await cb.answer(sc("merge session cancelled."))
            await cb.message.edit_text(title_only("merge session cancelled", "🚫"))
            return
        elif data == "m_start":
            mode = session["mode"]
            if mode == "v2v" and len(session["videos"]) < 2:
                await cb.answer(sc("send at least 2 videos to merge!"), show_alert=True)
                return
            if mode == "v2a" and (not session["videos"] or not session["audios"]):
                await cb.answer(sc("send 1 video and at least 1 audio file!"), show_alert=True)
                return
            if mode == "v2s" and (not session["videos"] or not session["subs"]):
                await cb.answer(sc("send 1 video and at least 1 subtitle file!"), show_alert=True)
                return
            if mode == "combo" and (not session["videos"] or (not session["audios"] and not session["subs"] and len(session["videos"]) < 2)):
                await cb.answer(sc("send 1 video + audio/subtitle files first!"), show_alert=True)
                return

            if mode == "combo" and len(session["videos"]) >= 2 and not session["audios"] and not session["subs"]:
                session["mode"] = "v2v"

            session["running"] = True
            await cb.answer(sc("starting merge task!"))

            class _UserCtx:
                def __init__(self, msg, user):
                    self._msg = msg
                    self.from_user = user
                def __getattr__(self, item):
                    return getattr(self._msg, item)

            asyncio.create_task(_execute_merge_task(client, cb.message, session, key, _UserCtx(cb.message, cb.from_user)))
            return

        text, markup = _build_merge_ui(session)
        try:
            await cb.message.edit_text(text, reply_markup=markup)
        except MessageNotModified:
            pass
    except Exception as e:
        LOGGER.error(f"Error in merge_callback_handler: {e}", exc_info=True)
        try:
            await cb.answer(sc(f"error: {str(e)[:120]}"), show_alert=True)
        except Exception:
            pass
