

import os
import shutil
import time
from os import execl as osexecl
from subprocess import run as srun
from sys import executable
from time import time

from psutil import (boot_time, cpu_count, cpu_percent, disk_usage,
                    net_io_counters, swap_memory, virtual_memory)
from cbgram import Client, filters
from cbgram.types import Message

from .. import botStartTime, download_dir, encode_dir, log
from ..utils.database.access_db import db
from ..utils.database.add_user import AddUserToDatabase
from ..utils.display_progress import TimeFormatter, humanbytes
from ..utils.helper import check_chat, delete_downloads, start_but
from ..utils.ui import card, sc, title_only, tree

import random

SIZE_UNITS = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']

START_IMAGES = [
    "https://imgyx.pages.dev/0DQNi",
    "https://imgyx.pages.dev/wdnkl",
    "https://imgyx.pages.dev/ie3RW",
    "https://imgyx.pages.dev/q0yyF",
    "https://imgyx.pages.dev/031KP"
]

_last_start_img = None


def get_random_start_image():
    global _last_start_img
    available = [img for img in START_IMAGES if img != _last_start_img]
    chosen = random.choice(available)
    _last_start_img = chosen
    return chosen


def uptime():
    """ returns uptime """
    return TimeFormatter(time.time() - botStartTime)


def build_start_text(mention):
    return (
        f"<blockquote><b>👋 Hᴇʏ ɢᴏʀɢᴇᴏᴜꜱ, {mention}! ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ᴛʜᴇ Mᴏsᴛ Aᴅᴠᴀɴᴄᴇᴅ Vɪᴅᴇᴏ Eɴᴄᴏᴅɪɴɢ &amp; Mᴇᴅɪᴀ Bᴏᴛ!</b></blockquote>\n"
        f"<blockquote expandable><b>ᴡɪᴛʜ ᴍʏ ᴘᴏᴡᴇʀꜰᴜʟ ꜰᴇᴀᴛᴜʀᴇs, ʏᴏᴜ ᴄᴀɴ ᴄᴏᴍᴘʀᴇss ᴠɪᴅᴇᴏs ᴛᴏ 360ᴘ–1080ᴘ, ᴍᴇʀɢᴇ ᴍᴜʟᴛɪ-ᴀᴜᴅɪᴏ &amp; sᴜʙᴛɪᴛʟᴇs, ᴇᴅɪᴛ/ʀᴇᴍᴏᴠᴇ ᴛʀᴀᴄᴋs ʟᴏssʟᴇssʟʏ, ᴀɴᴅ ɢᴇɴᴇʀᴀᴛᴇ ᴍᴇᴅɪᴀɪɴғᴏ, sᴀᴍᴘʟᴇs &amp; sᴄʀᴇᴇɴsʜᴏᴛs ᴀᴛ ʙʟᴀᴢɪɴɢ sᴘᴇᴇᴅs.</b></blockquote>\n"
        f"<blockquote><b>🔹 ʀᴇᴀᴅʏ ᴛᴏ ʙᴇɢɪɴ? ᴊᴜsᴛ sᴇɴᴅ ᴍᴇ ᴀɴʏ ꜰɪʟᴇ! 🔹 ᴄʜᴇᴄᴋ /settings ʙᴇғᴏʀᴇ sᴛᴀʀᴛɪɴɢ ʏᴏᴜʀ ғɪʀsᴛ ᴊᴏʙ.</b></blockquote>"
    )


def build_help_text(with_support=True):
    return (
        "📜 <b>ᴜꜱᴇʀ ᴄᴏᴍᴍᴀɴᴅꜱ ʟɪꜱᴛ:</b>\n"
        "<blockquote expandable><b>• /start - ꜱᴛᴀʀᴛ ᴛʜᴇ ʙᴏᴛ &amp; ᴄʜᴇᴄᴋ ꜱᴛᴀᴛᴜꜱ\n"
        "• /360p, /480p, /540p, /576p, /720p, /1080p › ᴄᴏᴍᴘʀᴇꜱꜱ ᴅɪʀᴇᴄᴛʟʏ (ᴏᴘᴛɪᴏɴᴀʟ: -crf23 ᴏʀ -crf 23)\n"
        "• /fetch › ᴇɴᴄᴏᴅᴇ ᴜʀʟ / ᴍᴀɢɴᴇᴛ / ᴛᴏʀʀᴇɴᴛ (/fetch [url] | [filename])\n"
        "• /batch › ᴇɴᴄᴏᴅᴇ ʟɪɴᴋꜱ ɪɴ ʙᴀᴛᴄʜ\n"
        "• /merge › ᴍᴇʀɢᴇ ᴠɪᴅᴇᴏ+ᴠɪᴅᴇᴏ, ᴍᴜʟᴛɪ-ᴀᴜᴅɪᴏ, ᴄᴜꜱᴛᴏᴍ ꜱᴜʙꜱ, ᴏʀ ᴀʟʟ-ɪɴ-ᴏɴᴇ (/add)\n"
        "• /streams › ʀᴇᴍᴏᴠᴇ ᴏʀ ᴋᴇᴇᴘ ꜱᴘᴇᴄɪꜰɪᴄ ᴀᴜᴅɪᴏ &amp; ꜱᴜʙ ᴛʀᴀᴄᴋꜱ (/rmaudio, /rmsub)\n"
        "• /queue › ᴄʜᴇᴄᴋ ᴄᴜʀʀᴇɴᴛ ǫᴜᴇᴜᴇ ꜱᴛᴀᴛᴜꜱ\n"
        "• /settings › ᴄᴜꜱᴛᴏᴍɪᴢᴇ ʏᴏᴜʀ ᴠɪᴅᴇᴏ &amp; ᴀᴜᴛᴏ-ʀᴇɴᴀᴍᴇ ᴏᴘᴛɪᴏɴꜱ\n"
        "• /stats › ᴄʜᴇᴄᴋ ᴍʏ ᴇɴɢɪɴᴇ ᴄᴏɴᴅɪᴛɪᴏɴ</b></blockquote>\n"
        "<b>✨ ɪꜰ ʏᴏᴜ ɴᴇᴇᴅ ᴜᴘᴅᴀᴛᴇꜱ ᴏʀ ꜱᴜᴘᴘᴏʀᴛ, ᴛᴀᴘ ᴛʜᴇ ʙᴜᴛᴛᴏɴꜱ ʙᴇʟᴏᴡ</b>"
    )


def build_about_text():
    return (
        "ℹ️<b> ᴀʙᴏᴜᴛ ᴛʜɪꜱ ʙᴏᴛ:</b>\n"
        "<blockquote><i>ᴀ ʜɪɢʜ-ᴘᴇʀꜰᴏʀᴍᴀɴᴄᴇ ᴀꜱʏɴᴄʜʀᴏɴᴏᴜꜱ ᴠɪᴅᴇᴏ ᴘʀᴏᴄᴇꜱꜱɪɴɢ, ᴄᴏᴍᴘʀᴇꜱꜱɪᴏɴ &amp; ᴇɴᴄᴏᴅɪɴɢ ʙᴏᴛ.</i></blockquote>\n"
        "<blockquote><b>🤖 ʙᴏᴛ ᴅᴇᴛᴀɪʟꜱ:</b>\n"
        "<b>• ᴠᴇʀꜱɪᴏɴ:</b> <code>4.𝟶.1</code>\n"
        "<b>• ꜰʀᴀᴍᴇᴡᴏʀᴋ:</b> <code>ᴄʙɢʀᴀᴍ</code>\n"
        "<b>• ᴅᴀᴛᴀʙᴀꜱᴇ:</b> <code>ᴍᴏɴɢᴏᴅʙ</code> (ᴍᴏᴛᴏʀ-ᴀꜱʏɴᴄɪᴏ)\n"
        "<b>• ᴅᴇᴠᴇʟᴏᴘᴇʀ: <a href=\"https://t.me/OG_Luffytaro\">Lᴜғғʏᴛᴀʀᴏ シ︎</a></b></blockquote>"
    )


@Client.on_message(filters.command('start'))
async def start_message(app, message):
    c = await check_chat(message, chat='Both')
    if not c:
        return
    await AddUserToDatabase(app, message)

    # FileShare deep links use /start file_<message_id> and copy the stored
    # file from LOG_CHANNEL (configured via config.env) to the requesting user.
    payload = message.command[1] if len(message.command) > 1 else ''
    if payload.startswith('file_'):
        raw_message_id = payload[5:]
        if not raw_message_id.isdigit():
            await message.reply_text('Invalid file link.')
            return
        try:
            await app.copy_message(
                chat_id=message.chat.id,
                from_chat_id=log,
                message_id=int(raw_message_id),
            )
        except Exception:
            await message.reply_text(
                'Sorry, this file link is unavailable. Please contact the bot admin.'
            )
        return

    img = get_random_start_image()
    text = build_start_text(message.from_user.mention())
    try:
        await message.reply_photo(photo=img, caption=text, reply_markup=start_but)
    except Exception:
        text_with_img = f"<a href='{img}'>&#8203;</a>" + text
        await message.reply_text(text=text_with_img, reply_markup=start_but, disable_web_page_preview=False)


@Client.on_message(filters.command('help'))
async def help_message(app, message):
    c = await check_chat(message, chat='Both')
    if not c:
        return
    await AddUserToDatabase(app, message)
    from cbgram.types import InlineKeyboardMarkup
    from ..utils.helper import StyledButton
    help_but = InlineKeyboardMarkup([
        [StyledButton("ᴜᴘᴅᴀᴛᴇꜱ", url="https://t.me/Unrated_Coder", style="primary"), StyledButton("ꜱᴜᴘᴘᴏʀᴛ", url="https://t.me/anireal_support", style="primary")],
        [StyledButton("ʙᴀᴄᴋ", callback_data="start_menu", style="primary"), StyledButton("ᴄʟᴏꜱᴇ", callback_data="closeMeh", style="danger")],
    ])
    await message.reply(text=build_help_text(), disable_web_page_preview=True, reply_markup=help_but)


@Client.on_message(filters.command('stats'))
async def show_status_count(_, event: Message):
    c = await check_chat(event, chat='Both')
    if not c:
        return
    await AddUserToDatabase(_, event)
    text = await show_status(_)
    await event.reply_text(text)


async def show_status(_):
    currentTime = TimeFormatter(time() - botStartTime)
    osUptime = TimeFormatter(time() - boot_time())
    total, used, free, disk = disk_usage('/')
    total = humanbytes(total)
    used = humanbytes(used)
    free = humanbytes(free)
    sent = humanbytes(net_io_counters().bytes_sent)
    recv = humanbytes(net_io_counters().bytes_recv)
    cpuUsage = cpu_percent(interval=0.5)
    mem = virtual_memory()
    mem_t = humanbytes(mem.total)
    mem_a = humanbytes(mem.available)
    mem_u = humanbytes(mem.used)
    total_users = await db.total_users_count()

    return card(
        "engine status & health",
        rows=[
            ("bot uptime", currentTime or "0s"),
            ("os uptime", osUptime or "0s"),
            ("storage", f"{used} / {total} ({free} free)"),
            ("cpu load", f"{cpuUsage}%"),
            ("ram", f"{mem_u} / {mem_t} ({mem_a} free)"),
            ("traffic", f"⬆️ {sent} | ⬇️ {recv}"),
            ("users", total_users),
        ],
        icon="🔥",
    )


async def showw_status(_):
    return await show_status(_)


@Client.on_message(filters.command('clean'))
async def delete_files(_, message):
    c = await check_chat(message, chat='Sudo')
    if not c:
        return
    msg = await message.reply_text(title_only("cleaning junk, wait a bit", "🧹"))
    cleaned = delete_downloads()
    if cleaned:
        await msg.edit_text(title_only("cleaned up all junk files", "🧹"))
    else:
        await msg.edit_text(title_only("no junk found", "✨"))


@Client.on_message(filters.command('restart'))
async def font_message(app, message):
    c = await check_chat(message, chat='Sudo')
    if not c:
        return
    await AddUserToDatabase(app, message)
    import json
    import sys
    from .. import data as task_queue

    reply = await message.reply_text(card('rebooting engines', rows=[('status', 'stopping active tasks & alerting users...')], icon='🔄'))

    # Collect all users with active or queued tasks
    notify_targets = set()
    status_path = os.path.join(download_dir, "status.json")
    if os.path.exists(status_path):
        try:
            with open(status_path, "r") as f:
                st = json.load(f)
            if st.get("running") and st.get("user"):
                notify_targets.add((int(st["user"]), int(st["user"])))
        except Exception:
            pass
        try:
            os.remove(status_path)
        except Exception:
            pass

    for item in list(task_queue):
        try:
            u = getattr(item, "from_user", None)
            ch = getattr(item, "chat", None)
            if ch and u:
                notify_targets.add((ch.id, u.id))
        except Exception:
            pass
    task_queue.clear()

    try:
        from .merge import merge_sessions
        for (cid, uid), sess in list(merge_sessions.items()):
            if sess.get("running"):
                notify_targets.add((cid, uid))
        merge_sessions.clear()
    except Exception:
        pass

    try:
        from .streams import stream_sessions
        for (cid, _mid), sess in list(stream_sessions.items()):
            if sess.get("running") and sess.get("user_id"):
                notify_targets.add((cid, sess["user_id"]))
        stream_sessions.clear()
    except Exception:
        pass

    # Alert affected users that their task was stopped due to bot restart
    alert_text = card(
        "task stopped · restarting",
        rows=[("reason", "bot is restarting for updates"), ("action", "please resend your file in a few seconds")],
        icon="⚠️",
    )
    for cid, _uid in notify_targets:
        try:
            await app.send_message(chat_id=cid, text=alert_text)
        except Exception:
            pass

    # Save restart confirmation target so __main__.py confirms after reboot
    try:
        os.makedirs(download_dir, exist_ok=True)
        with open(os.path.join(download_dir, "restart_msg.json"), "w") as f:
            json.dump({"chat_id": reply.chat.id, "msg_id": reply.id, "notified": len(notify_targets)}, f)
    except Exception:
        pass

    sys.stdout.flush()
    sys.stderr.flush()
    try:
        await app.stop()
    except Exception:
        pass
    os.execv(sys.executable, [sys.executable, "-m", "VideoEncoder"])


@Client.on_message(filters.command('update'))
async def update_message(app, message):
    c = await check_chat(message, chat='Sudo')
    if not c:
        return
    await AddUserToDatabase(app, message)
    reply = await message.reply_text(card('fetching fresh updates', rows=[('status', 'getting ready for you')], icon='📶'))
    textx = card("updated successfully", rows=[("status", "everything is up to date")], icon="✅")
    await reply.edit_text(textx)
    try:
        await app.stop()
    finally:
        srun([f"bash run.sh"], shell=True)
