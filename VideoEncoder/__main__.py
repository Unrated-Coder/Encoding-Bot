
import shutil
import dns.resolver
from cbgram import idle
from cbgram.types import BotCommand

from . import LOGGER, app, log

dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
dns.resolver.default_resolver.nameservers = [
    '8.8.8.8']  # this is a google public dns


def _check_encoding_tools():
    from .utils.fast_transfer import log_transfer_engine_status
    log_transfer_engine_status(LOGGER)
    required_tools = ["ffmpeg", "ffprobe"]
    optional_tools = ["mkvextract", "mkvmerge", "mediainfo", "aria2c", "7z", "unzip", "fc-cache"]
    missing_req = [t for t in required_tools if not shutil.which(t)]
    missing_opt = [t for t in optional_tools if not shutil.which(t)]
    if missing_req:
        LOGGER.error(f"Missing REQUIRED encoding tools: {', '.join(missing_req)}")
    if missing_opt:
        LOGGER.warning(f"Missing optional encoding tools: {', '.join(missing_opt)}")
    if not missing_req and not missing_opt:
        LOGGER.info("All encoding tools detected and ready.")


async def main():
    _check_encoding_tools()
    await app.start()
    try:
        commands = [
    BotCommand("start", "⚡ ᴄʜᴇᴄᴋ ʙᴏᴛ ᴀʟɪᴠᴇ ꜱᴛᴀᴛᴜꜱ"),
    BotCommand("help", "✨ ᴅɪꜱᴘʟᴀʏ ʜᴇʟᴘ ᴍᴇɴᴜ & ᴄᴏᴍᴍᴀɴᴅꜱ"),
    BotCommand("status", "🔥 ᴠɪᴇᴡ ꜱᴇʀᴠᴇʀ ꜱᴛᴀᴛɪꜱᴛɪᴄꜱ & ᴀᴄᴛɪᴠᴇ ᴛᴀꜱᴋꜱ"),
    BotCommand("fetch", "🌐 ᴅᴏᴡɴʟᴏᴀᴅ & ᴇɴᴄᴏᴅᴇ ᴜʀʟ / ᴛᴏʀʀᴇɴᴛ"),
    BotCommand("batch", "📦 ʙᴀᴛᴄʜ ᴇɴᴄᴏᴅᴇ ᴍᴜʟᴛɪᴘʟᴇ ʟɪɴᴋꜱ"),
    BotCommand("queue", "📋 ᴠɪᴇᴡ ᴄᴜʀʀᴇɴᴛ ᴛᴀꜱᴋ ǫᴜᴇᴜᴇ"),
    BotCommand("clear", "🗑 ᴄʟᴇᴀʀ ᴘʀᴏᴄᴇꜱ%ɪɴɢ ǫᴜᴇᴜᴇ"),
    BotCommand("360p", "⚡ ᴇɴᴄᴏᴅᴇ ᴠɪᴅᴇᴏ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 360ᴘ"),
    BotCommand("480p", "⚡ ᴇɴᴄᴏᴅᴇ ᴠɪᴅᴇᴏ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 480ᴘ"),
    BotCommand("540p", "⚡ ᴇɴᴄᴏᴅᴇ ᴠɪᴅᴇᴏ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 540ᴘ"),
    BotCommand("576p", "⚡ ᴇɴᴄᴏᴅᴇ ᴠɪᴅᴇᴏ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 576ᴘ"),
    BotCommand("720p", "⚡ ᴇɴᴄᴏᴅᴇ ᴠɪᴅᴇᴏ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 720ᴘ"),
    BotCommand("1080p", "⚡ ᴇɴᴄᴏᴅᴇ ᴠɪᴅᴇᴏ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 1080p"),
    BotCommand("settings", "⚙️ ᴍᴀɴᴀɢᴇ ᴇɴᴄᴏᴅɪɴɢ & ʀᴇɴᴀᴍᴇ ꜱᴇᴛᴛɪɴɢꜱ"),
    BotCommand("af", "🔊 ᴀᴜᴅɪᴏ ꜱᴛʀᴇᴀᴍ & ʟᴀɴɢᴜᴀɢᴇ ꜱᴇʟᴇᴄᴛᴏʀ"),
    BotCommand("merge", "🔀 ᴍᴇʀɢᴇ ᴠɪᴅᴇᴏ, ᴍᴜʟᴛɪ-ᴀᴜᴅɪᴏ & ꜱᴜʙᴛɪᴛʟᴇꜱ"),
    BotCommand("add", "➕ ᴀᴅᴅ ꜰɪʟᴇ ᴛᴏ ᴀᴄᴛɪᴠᴇ ᴍᴇʀɢᴇ ǫᴜᴇᴜᴇ"),
    BotCommand("streams", "✂️ ʀᴇᴍᴏᴠᴇ / ᴋᴇᴇᴘ ᴀᴜᴅɪᴏ & ꜱᴜʙ ᴛʀᴀᴄᴋꜱ"),
    BotCommand("ping", "🏓 ᴄʜᴇᴄᴋ ʙᴏᴛ ʟᴀᴛᴇɴᴄʏ"),
    BotCommand("cancel", "🛑 ᴄᴀɴᴄᴇʟ ᴀᴄᴛɪᴠᴇ ᴛᴀꜱᴋ"),
    BotCommand("mediainfo", "📊 ɪɴꜱᴘᴇᴄᴛ ᴍᴇᴅɪᴀ ꜱᴛʀᴇᴀᴍ ɪɴꜰᴏ"),
    BotCommand("encode", "🎬 ᴇɴᴄᴏᴅᴇ ᴡɪᴛʜ ʏᴏᴜʀ ꜱᴇᴛᴛɪɴɢꜱ"),
    BotCommand("compress", "📦 ᴄᴏᴍᴘʀᴇꜱꜱ ᴠɪᴅᴇᴏ ꜱɪᴢᴇ"),
    BotCommand("mux", "🔀 ᴍᴜx ᴠɪᴅᴇᴏ, ᴀᴜᴅɪᴏ & ꜱᴜʙꜱ"),
    BotCommand("extract", "📤 ᴇxᴛʀᴀᴄᴛ ᴀᴜᴅɪᴏ / ꜱᴜʙ ᴛʀᴀᴄᴋꜱ"),
    BotCommand("sub", "💬 ᴀᴅᴅ / ʙᴜʀɴ ꜱᴜʙᴛɪᴛʟᴇꜱ"),
    BotCommand("watermark", "💧 ᴡᴀᴛᴇʀᴍᴀʀᴋ ꜱᴇᴛᴛɪɴɢꜱ"),
    BotCommand("metadata", "🏷️ ᴍᴇᴛᴀᴅᴀᴛᴀ & ʀᴇɴᴀᴍᴇ ᴇᴅɪᴛᴏʀ"),
    BotCommand("sample", "🎞️ ɢᴇɴᴇʀᴀᴛᴇ ᴘʀᴇᴠɪᴇᴡ ꜱᴀᴍᴘʟᴇ"),
    BotCommand("ss", "📸 ᴄᴀᴘᴛᴜʀᴇ ꜱᴄʀᴇᴇɴꜱʜᴏᴛꜱ"),
    BotCommand("broadcast", "📢 ʙʀᴏᴀᴅᴄᴀꜱᴛ ᴛᴏ ᴀʟʟ ᴜꜱᴇʀꜱ"),
    BotCommand("ban", "🚫 ʙᴀɴ ᴀ ᴜꜱᴇʀ"),
    BotCommand("unban", "✅ ᴜɴʙᴀɴ ᴀ ᴜꜱᴇʀ"),
    BotCommand("setthumb", "🖼 ꜱᴇᴛ ᴄᴜꜱᴛᴏᴍ ᴛʜᴜᴍʙɴᴀɪʟ"),
    BotCommand("viewthumb", "👁 ᴠɪᴇᴡ ᴄᴜʀʀᴇɴᴛ ᴄᴜꜱᴛᴏᴍ ᴛʜᴜᴍʙɴᴀɪʟ"),
    BotCommand("delthumb", "🗑 ᴅᴇʟᴇᴛᴇ ᴄᴜꜱᴛᴏᴍ ᴛʜᴜᴍʙɴᴀɪʟ"),
    BotCommand("clean", "🧹 ᴄʟᴇᴀʀ ᴛᴇᴍᴘᴏʀᴀʀʏ ᴊᴜɴᴋ ꜰɪʟᴇꜱ"),
    BotCommand("update", "📶 ᴘᴜʟʟ ʟᴀᴛᴇꜱᴛ ʙᴏᴛ ᴜᴘᴅᴀᴛᴇꜱ"),
    BotCommand("restart", "🔄 ʀᴇʙᴏᴏᴛ ᴛʜᴇ ʙᴏᴛ ᴇɴɢɪɴᴇ")
]

        await app.set_bot_commands(commands)
    except Exception as e:
        pass
    try:
        import json, os
        from . import download_dir
        rmsg_path = os.path.join(download_dir, "restart_msg.json")
        if os.path.exists(rmsg_path):
            with open(rmsg_path, "r") as f:
                rmsg = json.load(f)
            os.remove(rmsg_path)
            n_users = rmsg.get("notified", 0)
            await app.edit_message_text(
                chat_id=rmsg["chat_id"],
                message_id=rmsg["msg_id"],
                text=f"<b>✅ Restart Done!</b>\n├ <b>Status</b> › Ready for action\n╰ <b>Users Notified</b> › {n_users}",
            )
    except Exception as _re:
        LOGGER.warning(f"restart_msg confirm failed: {_re}")
    await app.send_message(chat_id=log, text=f'<b>Bot Started! @{(await app.get_me()).username}</b>')
    await idle()
    await app.stop()

app.loop.run_until_complete(main())
