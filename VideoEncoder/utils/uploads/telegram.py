import asyncio
import os
import time

from cbgram.errors import FloodWait

from ... import LOGGER, app, download_dir, log
from ..database.access_db import db
from ..display_progress import _get_floodwait_seconds, progress_for_hydrogram
from ..encoding import get_duration, get_thumbnail, get_width_height
from .cover import get_video_cover_kwarg, prepare_fhd_cover, prepare_thumb_320


def _sanitize_thumb(thumb_path):
    if not thumb_path or not isinstance(thumb_path, str):
        return None
    if not os.path.isfile(thumb_path):
        return None
    try:
        size = os.path.getsize(thumb_path)
        if size <= 0:
            return None
        return thumb_path
    except OSError:
        return None


def _build_fallback_link(resp):
    if not resp:
        return None
    link = getattr(resp, 'link', None)
    if link:
        return link
    chat = getattr(resp, 'chat', None)
    if not chat:
        return None
    if getattr(chat, 'username', None):
        return f"https://t.me/{chat.username}/{resp.id}"
    chat_id_str = str(chat.id).replace('-100', '')
    return f"https://t.me/c/{chat_id_str}/{resp.id}"


async def _fileshare_link(log_msg):
    """Build a bot deep link that serves the stored channel message on /start."""
    if not log_msg:
        return None
    try:
        me = await app.get_me()
        if me and me.username:
            return f"https://t.me/{me.username}?start=file_{log_msg.id}"
    except Exception:
        pass
    return getattr(log_msg, "link", None)


async def upload_to_tg(new_file, message, msg):
    if not new_file or not os.path.isfile(new_file):
        raise FileNotFoundError(f"Output file not found for upload: {new_file}")
    if os.path.getsize(new_file) <= 0:
        raise ValueError(f"Output file is empty (0 bytes): {new_file}")

    os.makedirs(download_dir, exist_ok=True)

    c_time = time.time()
    filename = os.path.basename(new_file)
    duration = max(0, int(get_duration(new_file) or 0))
    user_id = message.from_user.id if getattr(message, "from_user", None) else 0

    thumb_mode = await db.get_thumb_mode(user_id) if user_id else "custom"
    fhd_cover_enabled = bool(await db.get_fhd_cover(user_id)) if user_id else False
    use_cover = fhd_cover_enabled or (str(thumb_mode).lower() == "cover")

    custom_thumb = await db.get_thumbnail(user_id) if user_id else None

    thumb = None
    fhd_cover_path = None
    temp_files = []

    try:
        if use_cover:
            cover_source_path = None
            source_is_video = False

            # Saved thumbnail (/setthumb) automatically becomes the 1920x1080 FHD Cover
            if custom_thumb:
                try:
                    cover_source_path = await app.download_media(
                        custom_thumb,
                        file_name=os.path.join(download_dir, f"src_thumb_{msg.id}_{int(time.time())}.jpg")
                    )
                    if cover_source_path:
                        temp_files.append(cover_source_path)
                except Exception as e:
                    LOGGER.warning(f"Failed to download custom thumb for FHD cover, falling back: {e}")

            if not _sanitize_thumb(cover_source_path):
                cover_source_path = new_file
                source_is_video = True

            fhd_cover_path = prepare_fhd_cover(
                cover_source_path,
                download_dir,
                is_video=source_is_video,
                seek_sec=duration / 4 if duration else 1,
            )
            if fhd_cover_path:
                temp_files.append(fhd_cover_path)
                thumb = prepare_thumb_320(fhd_cover_path, download_dir)
                if thumb:
                    temp_files.append(thumb)

        if not _sanitize_thumb(thumb) and custom_thumb and str(thumb_mode).lower() != "none":
            try:
                thumb = await app.download_media(
                    custom_thumb,
                    file_name=os.path.join(download_dir, f"thumb_{msg.id}_{int(time.time())}.jpg")
                )
                if thumb:
                    temp_files.append(thumb)
            except Exception as e:
                LOGGER.warning(f"Failed to download custom thumbnail, falling back to video frame: {e}")
                thumb = None

        if not _sanitize_thumb(thumb) and str(thumb_mode).lower() != "none":
            thumb = get_thumbnail(new_file, download_dir, duration / 4 if duration else 1)
            if thumb:
                temp_files.append(thumb)

        thumb = _sanitize_thumb(thumb)
        fhd_cover_path = _sanitize_thumb(fhd_cover_path)
        width, height = get_width_height(new_file)
        width = max(0, int(width or 0))
        height = max(0, int(height or 0))

        if user_id and await db.get_upload_as_doc(user_id) is True:
            link = await upload_doc(message, msg, c_time, filename, new_file, thumb=thumb)
        else:
            link = await upload_video(
                message, msg, new_file, filename,
                c_time, thumb, duration, width, height,
                cover=fhd_cover_path
            )
        return link
    finally:
        for fp in temp_files:
            if fp and os.path.isfile(fp):
                try:
                    os.remove(fp)
                except Exception:
                    pass


async def upload_video(message, msg, new_file, filename, c_time, thumb, duration, width, height, cover=None):
    if not new_file or not os.path.isfile(new_file) or os.path.getsize(new_file) <= 0:
        raise ValueError(f"Invalid video file for upload: {new_file}")

    active_thumb = _sanitize_thumb(thumb)
    active_cover = _sanitize_thumb(cover)
    resp = None
    last_err = None

    for attempt in range(3):
        try:
            extra_kwargs = get_video_cover_kwarg(message.reply_video, active_cover) if active_cover else {}
            resp = await message.reply_video(
                new_file,
                file_name=filename,
                supports_streaming=True,
                parse_mode=None,
                caption=filename,
                thumb=active_thumb,
                duration=max(0, int(duration or 0)),
                width=max(0, int(width or 0)),
                height=max(0, int(height or 0)),
                progress=progress_for_hydrogram,
                progress_args=("Uploading ...", msg, c_time),
                **extra_kwargs
            )
            last_err = None
            break
        except FloodWait as e:
            wait_s = _get_floodwait_seconds(e)
            LOGGER.warning(f"Upload video FloodWait ({wait_s}s), attempt {attempt + 1}/3")
            await asyncio.sleep(wait_s)
            last_err = e
        except Exception as e:
            last_err = e
            err_str = str(e).lower()
            LOGGER.warning(f"Upload video failed (attempt {attempt + 1}/3): {e}")
            if active_cover and any(k in err_str for k in ("cover", "video_cover", "unexpected keyword", "photo")):
                LOGGER.info("Retrying video upload without native video_cover...")
                active_cover = None
            elif active_thumb and any(k in err_str for k in ("thumb", "photo", "image", "dimensions", "jpeg")):
                LOGGER.info("Retrying video upload without thumbnail...")
                active_thumb = None
            await asyncio.sleep(min(2 ** attempt, 5))

    if last_err is not None or resp is None:
        raise last_err or RuntimeError("Telegram video upload returned empty response.")

    log_msg = None
    if resp and getattr(resp, "video", None) and log:
        try:
            log_extra = get_video_cover_kwarg(app.send_video, active_cover) if active_cover else {}
            log_msg = await app.send_video(
                log,
                resp.video.file_id,
                thumb=active_thumb,
                caption=filename,
                duration=max(0, int(duration or 0)),
                width=max(0, int(width or 0)),
                height=max(0, int(height or 0)),
                parse_mode=None,
                **log_extra
            )
        except Exception as e:
            LOGGER.warning(f"Failed to forward video to LOG_CHANNEL ({log}): {e}")

    link = await _fileshare_link(log_msg)
    if not link:
        link = _build_fallback_link(resp)

    return link


async def upload_doc(message, msg, c_time, filename, new_file, thumb=None):
    if not new_file or not os.path.isfile(new_file) or os.path.getsize(new_file) <= 0:
        raise ValueError(f"Invalid document file for upload: {new_file}")

    active_thumb = _sanitize_thumb(thumb)
    resp = None
    last_err = None

    for attempt in range(3):
        try:
            resp = await message.reply_document(
                new_file,
                file_name=filename,
                caption=filename,
                thumb=active_thumb,
                parse_mode=None,
                progress=progress_for_hydrogram,
                progress_args=("Uploading ...", msg, c_time)
            )
            last_err = None
            break
        except FloodWait as e:
            wait_s = _get_floodwait_seconds(e)
            LOGGER.warning(f"Upload document FloodWait ({wait_s}s), attempt {attempt + 1}/3")
            await asyncio.sleep(wait_s)
            last_err = e
        except Exception as e:
            last_err = e
            err_str = str(e).lower()
            LOGGER.warning(f"Upload document failed (attempt {attempt + 1}/3): {e}")
            if active_thumb and any(k in err_str for k in ("thumb", "photo", "image", "dimensions", "jpeg")):
                LOGGER.info("Retrying document upload without thumbnail...")
                active_thumb = None
            await asyncio.sleep(min(2 ** attempt, 5))

    if last_err is not None or resp is None:
        raise last_err or RuntimeError("Telegram document upload returned empty response.")

    log_msg = None
    if resp and getattr(resp, "document", None) and log:
        try:
            log_msg = await app.send_document(
                log,
                resp.document.file_id,
                thumb=active_thumb,
                caption=filename,
                parse_mode=None
            )
        except Exception as e:
            LOGGER.warning(f"Failed to forward document to LOG_CHANNEL ({log}): {e}")

    link = await _fileshare_link(log_msg)
    if not link:
        link = _build_fallback_link(resp)

    return link
