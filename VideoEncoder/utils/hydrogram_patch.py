import asyncio
import functools
import inspect
import io
import logging
import math
import os
from hashlib import md5
from pathlib import PurePath
from typing import Union, BinaryIO, Callable

import cbgram as hydrogram
from cbgram import StopTransmission
from cbgram import raw
from cbgram.errors import FloodWait
from cbgram.session import Session
try:
    from cbgram.methods.advanced.save_file import SaveFile
except Exception:
    SaveFile = None

log = logging.getLogger(__name__)


def _floodwait_sleep(err, default: float = 5.0) -> float:
    val = getattr(err, "value", None)
    if val is None:
        val = getattr(err, "x", default)
    try:
        return max(1.0, float(val))
    except (TypeError, ValueError):
        return default


async def save_file(
    self: "hydrogram.Client",
    path: Union[str, BinaryIO],
    file_id: int = None,
    file_part: int = 0,
    progress: Callable = None,
    progress_args: tuple = ()
):
    """Upload a file onto Telegram servers with chunk retries and error propagation."""
    semaphore = getattr(self, "save_file_semaphore", None)
    if semaphore:
        async with semaphore:
            return await _save_file_internal(self, path, file_id, file_part, progress, progress_args)
    else:
        return await _save_file_internal(self, path, file_id, file_part, progress, progress_args)


async def _save_file_internal(
    self: "hydrogram.Client",
    path: Union[str, BinaryIO],
    file_id: int = None,
    file_part: int = 0,
    progress: Callable = None,
    progress_args: tuple = ()
):
    if path is None:
        return None

    part_size = 512 * 1024
    opened_file = False

    if isinstance(path, (str, PurePath)):
        fp = open(path, "rb")
        opened_file = True
    elif isinstance(path, io.IOBase):
        fp = path
    else:
        raise ValueError("Invalid file. Expected a file path as string or a binary (not text) file pointer")

    session = None
    workers = []
    queue = None

    try:
        file_name = getattr(fp, "name", "file.jpg")
        if isinstance(file_name, (str, PurePath)):
            file_name = os.path.basename(str(file_name)) or "file.jpg"

        fp.seek(0, io.SEEK_END)
        file_size = fp.tell()
        fp.seek(0)

        if file_size == 0:
            raise ValueError("File size equals to 0 B")

        is_premium = getattr(self.me, "is_premium", False) if getattr(self, "me", None) else False
        file_size_limit_mib = 4000 if is_premium else 2000

        if file_size > file_size_limit_mib * 1024 * 1024:
            raise ValueError(f"Can't upload files bigger than {file_size_limit_mib} MiB")

        file_total_parts = int(math.ceil(file_size / part_size))
        is_big = file_size > 10 * 1024 * 1024

        max_transmissions = getattr(self, "max_concurrent_transmissions", 4)
        workers_count = max(1, min(int(max_transmissions or 4), 4)) if is_big else 1

        is_missing_part = file_id is not None
        file_id = file_id or self.rnd_id()
        md5_sum = md5() if not is_big and not is_missing_part else None

        session = Session(
            self, await self.storage.dc_id(), await self.storage.auth_key(),
            await self.storage.test_mode(), is_media=True
        )
        await session.start()

        queue = asyncio.Queue(maxsize=max(2, workers_count * 2))
        worker_errors = []
        uploaded_bytes = 0
        progress_lock = asyncio.Lock()

        async def _report_progress(bytes_now):
            if not progress:
                return
            try:
                func = functools.partial(
                    progress,
                    min(bytes_now, file_size),
                    file_size,
                    *progress_args
                )
                if inspect.iscoroutinefunction(progress):
                    await func()
                else:
                    await self.loop.run_in_executor(self.executor, func)
            except StopTransmission:
                raise
            except Exception as pe:
                log.debug(f"Upload progress callback error: {pe}")

        async def worker():
            nonlocal uploaded_bytes
            while True:
                item = await queue.get()
                try:
                    if item is None:
                        return

                    if worker_errors:
                        continue

                    rpc, chunk_len = item
                    last_err = None
                    for attempt in range(4):
                        try:
                            await session.invoke(rpc)
                            last_err = None
                            break
                        except FloodWait as fw:
                            wait_s = _floodwait_sleep(fw)
                            log.warning(f"Upload chunk FloodWait ({wait_s}s), attempt {attempt + 1}/4")
                            await asyncio.sleep(wait_s)
                            last_err = fw
                        except StopTransmission as st:
                            worker_errors.append(st)
                            return
                        except Exception as e:
                            last_err = e
                            log.warning(f"Upload chunk failed (attempt {attempt + 1}/4): {e}")
                            await asyncio.sleep(min(2 ** attempt, 8))

                    if last_err is not None:
                        worker_errors.append(last_err)
                        log.error(f"Upload chunk permanently failed after retries: {last_err}")
                        continue

                    async with progress_lock:
                        uploaded_bytes += chunk_len
                        current_bytes = uploaded_bytes
                    await _report_progress(current_bytes)
                finally:
                    queue.task_done()

        workers = [self.loop.create_task(worker()) for _ in range(workers_count)]

        fp.seek(part_size * file_part)

        while True:
            if worker_errors:
                raise worker_errors[0]

            chunk = fp.read(part_size)

            if not chunk:
                if not is_big and not is_missing_part:
                    md5_sum = "".join([hex(i)[2:].zfill(2) for i in md5_sum.digest()])
                break

            if is_big:
                rpc = raw.functions.upload.SaveBigFilePart(
                    file_id=file_id,
                    file_part=file_part,
                    file_total_parts=file_total_parts,
                    bytes=chunk
                )
            else:
                rpc = raw.functions.upload.SaveFilePart(
                    file_id=file_id,
                    file_part=file_part,
                    bytes=chunk
                )

            await queue.put((rpc, len(chunk)))

            if is_missing_part:
                break

            if not is_big and not is_missing_part:
                md5_sum.update(chunk)

            file_part += 1

        # Wait for all queued chunks to finish uploading
        await queue.join()

        if worker_errors:
            raise worker_errors[0]

        if is_missing_part:
            return None

        if is_big:
            return raw.types.InputFileBig(
                id=file_id,
                parts=file_total_parts,
                name=file_name,
            )
        else:
            return raw.types.InputFile(
                id=file_id,
                parts=file_total_parts,
                name=file_name,
                md5_checksum=md5_sum
            )
    except StopTransmission:
        raise
    finally:
        if queue is not None and workers:
            for _ in workers:
                await queue.put(None)
            await asyncio.gather(*workers, return_exceptions=True)

        if session is not None:
            try:
                await session.stop()
            except Exception:
                pass

        if opened_file:
            try:
                fp.close()
            except Exception:
                pass


# Only override save_file with the Python retry patch when cbgram+cbcrypto Rust engine isn't active
try:
    from .fast_transfer import HAS_CBGRAM as _HAS_CBGRAM, HAS_CBCRYPTO as _HAS_CBCRYPTO
except Exception:
    _HAS_CBGRAM, _HAS_CBCRYPTO = False, False

if SaveFile is not None and not (_HAS_CBGRAM and _HAS_CBCRYPTO):
    SaveFile.save_file = save_file
    hydrogram.Client.save_file = save_file

# ==========================================================
# 🌟 MONKEYPATCH START (Buttons Color Support Enable Karein)
# ==========================================================

_original_btn_init = hydrogram.types.InlineKeyboardButton.__init__
_original_btn_write = hydrogram.types.InlineKeyboardButton.write


def patched_btn_init(self, text: str, callback_data: str = None, url: str = None, style: str = None, **kwargs):
    _original_btn_init(self, text=text, callback_data=callback_data, url=url, **kwargs)
    self.style = style


async def patched_btn_write(self, client=None):
    raw_button = await _original_btn_write(self, client)

    if hasattr(self, "style") and self.style:
        s = str(self.style).lower().strip().lstrip('#')
        style_obj = None

        # Check raw TL schema support
        if hasattr(raw.types, "KeyboardButtonStyle"):
            if s in ["primary", "blue"]:
                style_obj = raw.types.KeyboardButtonStyle(bg_primary=True)
            elif s in ["danger", "red"]:
                style_obj = raw.types.KeyboardButtonStyle(bg_danger=True)
            elif s in ["success", "green"]:
                style_obj = raw.types.KeyboardButtonStyle(bg_success=True)

        if style_obj:
            raw_button.style = style_obj
            # MTProto flag for style field
            if hasattr(raw_button, "flags"):
                raw_button.flags |= (1 << 10)

    return raw_button


hydrogram.types.InlineKeyboardButton.__init__ = patched_btn_init
hydrogram.types.InlineKeyboardButton.write = patched_btn_write
