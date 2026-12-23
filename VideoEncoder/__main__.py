
import shutil
import dns.resolver
from cbgram import idle
from cbgram.types import BotCommand, BotCommandScopeChat, BotCommandScopeDefault

from . import LOGGER, app, log, owner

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
        user_commands = [
            BotCommand("start", "⚡ ꜱᴛᴀʀᴛ ᴛʜᴇ ʙᴏᴛ & ᴄʜᴇᴄᴋ ꜱᴛᴀᴛᴜꜱ"),
            BotCommand("360p", "⚡ ᴄᴏᴍᴘʀᴇꜱꜱ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 360ᴘ"),
            BotCommand("480p", "⚡ ᴄᴏᴍᴘʀᴇꜱꜱ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 480ᴘ"),
            BotCommand("540p", "⚡ ᴄᴏᴍᴘʀᴇꜱꜱ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 540ᴘ"),
            BotCommand("576p", "⚡ ᴄᴏᴍᴘʀᴇꜱꜱ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 576ᴘ"),
            BotCommand("720p", "⚡ ᴄᴏᴍᴘʀᴇꜱꜱ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 720ᴘ"),
            BotCommand("1080p", "⚡ ᴄᴏᴍᴘʀᴇꜱꜱ ᴅɪʀᴇᴄᴛʟʏ ᴛᴏ 1080ᴘ"),
            BotCommand("fetch", "🌐 ᴇɴᴄᴏᴅᴇ ᴜʀʟ / ᴍᴀɢɴᴇᴛ / ᴛᴏʀʀᴇɴᴛ"),
            BotCommand("batch", "📦 ᴇɴᴄᴏᴅᴇ ʟɪɴᴋꜱ ɪɴ ʙᴀᴛᴄʜ"),
            BotCommand("merge", "🔀 ᴍᴇʀɢᴇ ᴠɪᴅᴇᴏ, ᴍᴜʟᴛɪ-ᴀᴜᴅɪᴏ & ꜱᴜʙꜱ"),
            BotCommand("add", "➕ ᴀᴅᴅ ꜰɪʟᴇ ᴛᴏ ᴀᴄᴛɪᴠᴇ ᴍᴇʀɢᴇ ǫᴜᴇᴜᴇ"),
            BotCommand("streams", "✂️ ʀᴇᴍᴏᴠᴇ / ᴋᴇᴇᴘ ᴀᴜᴅɪᴏ & ꜱᴜʙ ᴛʀᴀᴄᴋꜱ"),
            BotCommand("queue", "📋 ᴄʜᴇᴄᴋ ᴄᴜʀʀᴇɴᴛ ǫᴜᴇᴜᴇ ꜱᴛᴀᴛᴜꜱ"),
            BotCommand("settings", "⚙️ ᴠɪᴅᴇᴏ & ᴀᴜᴛᴏ-ʀᴇɴᴀᴍᴇ ꜱᴇᴛᴛɪɴɢꜱ"),
            BotCommand("stats", "📊 ᴄʜᴇᴄᴋ ᴇɴɢɪɴᴇ ᴄᴏɴᴅɪᴛɪᴏɴ"),
        ]
        owner_commands = [
            BotCommand("1080p", "⚡ ᴇɴᴄᴏᴅᴇ ᴛᴏ 1080ᴘ"),
            BotCommand("360p", "⚡ ᴇɴᴄᴏᴅᴇ ᴛᴏ 360ᴘ"),
            BotCommand("480p", "⚡ ᴇɴᴄᴏᴅᴇ ᴛᴏ 480ᴘ"),
            BotCommand("540p", "⚡ ᴇɴᴄᴏᴅᴇ ᴛᴏ 540ᴘ"),
            BotCommand("576p", "⚡ ᴇɴᴄᴏᴅᴇ ᴛᴏ 576ᴘ"),
            BotCommand("720p", "⚡ ᴇɴᴄᴏᴅᴇ ᴛᴏ 720ᴘ"),
            BotCommand("add", "➕ ᴀᴅᴅ ꜰɪʟᴇ ᴛᴏ ᴍᴇʀɢᴇ ǫᴜᴇᴜᴇ"),
            BotCommand("addchat", "✅ ᴀᴜᴛʜᴏʀɪᴢᴇ ᴄʜᴀᴛ / ᴜꜱᴇʀ"),
            BotCommand("addsudo", "👑 ᴀᴅᴅ ꜱᴜᴅᴏ ᴏᴘᴇʀᴀᴛᴏʀ"),
            BotCommand("af", "🔊 ᴀᴜᴅɪᴏ ꜱᴛʀᴇᴀᴍ & ʟᴀɴɢ ꜱᴇʟᴇᴄᴛᴏʀ"),
            BotCommand("ban", "🚫 ʙᴀɴ ᴀ ᴜꜱᴇʀ"),
            BotCommand("batch", "📦 ʙᴀᴛᴄʜ ᴇɴᴄᴏᴅᴇ ʟɪɴᴋꜱ"),
            BotCommand("broadcast", "📢 ʙʀᴏᴀᴅᴄᴀꜱᴛ ᴛᴏ ᴀʟʟ ᴜꜱᴇʀꜱ"),
            BotCommand("cancel", "🛑 ᴄᴀɴᴄᴇʟ ᴀᴄᴛɪᴠᴇ ᴛᴀꜱᴋ"),
            BotCommand("clean", "🧹 ᴄʟᴇᴀʀ ᴊᴜɴᴋ ꜰɪʟᴇꜱ"),
            BotCommand("clear", "🗑 ᴄʟᴇᴀʀ ᴘʀᴏᴄᴇꜱꜱɪɴɢ ǫᴜᴇᴜᴇ"),
            BotCommand("compress", "📦 ᴄᴏᴍᴘʀᴇꜱꜱ ᴠɪᴅᴇᴏ ꜱɪᴢᴇ"),
            BotCommand("del_thumb", "🗑 ᴅᴇʟᴇᴛᴇ ᴛʜᴜᴍʙɴᴀɪʟ"),
            BotCommand("delsudo", "➖ ʀᴇᴍᴏᴠᴇ ꜱᴜᴅᴏ ᴏᴘᴇʀᴀᴛᴏʀ"),
            BotCommand("delthumb", "🗑 ᴅᴇʟᴇᴛᴇ ᴛʜᴜᴍʙɴᴀɪʟ"),
            BotCommand("dupload", "📄 ᴜᴘʟᴏᴀᴅ ʟᴏᴄᴀʟ ꜰɪʟᴇ ᴀꜱ ᴅᴏᴄ"),
            BotCommand("encode", "🎬 ᴇɴᴄᴏᴅᴇ ᴡɪᴛʜ ʏᴏᴜʀ ꜱᴇᴛᴛɪɴɢꜱ"),
            BotCommand("exec", "🐍 ᴇxᴇᴄᴜᴛᴇ ᴘʏᴛʜᴏɴ (ᴏᴡɴᴇʀ)"),
            BotCommand("extract", "📤 ᴇxᴛʀᴀᴄᴛ ᴀᴜᴅɪᴏ / ꜱᴜʙ ᴛʀᴀᴄᴋꜱ"),
            BotCommand("fetch", "🌐 ᴅᴏᴡɴʟᴏᴀᴅ & ᴇɴᴄᴏᴅᴇ ᴜʀʟ/ᴛᴏʀʀᴇɴᴛ"),
            BotCommand("gupload", "☁️ ᴜᴘʟᴏᴀᴅ ʟᴏᴄᴀʟ ꜰɪʟᴇ ᴛᴏ ᴅʀɪᴠᴇ"),
            BotCommand("help", "📜 ᴅɪꜱᴘʟᴀʏ ʜᴇʟᴘ ᴍᴇɴᴜ"),
            BotCommand("logs", "📋 ꜰᴇᴛᴄʜ ʀᴜɴᴛɪᴍᴇ ʟᴏɢꜱ"),
            BotCommand("mediainfo", "📊 2ᴍʙ ᴍᴇᴅɪᴀɪɴꜰᴏ (ɢʀᴀᴘʜ.ᴏʀɢ)"),
            BotCommand("merge", "🔀 ᴍᴇʀɢᴇ ꜱᴛᴜᴅɪᴏ"),
            BotCommand("metadata", "🏷 ᴍᴇᴛᴀᴅᴀᴛᴀ & ʀᴇɴᴀᴍᴇ ᴇᴅɪᴛᴏʀ"),
            BotCommand("mux", "🔀 ᴍᴜx ᴠɪᴅᴇᴏ, ᴀᴜᴅɪᴏ & ꜱᴜʙꜱ"),
            BotCommand("ping", "🏓 ᴄʜᴇᴄᴋ ʙᴏᴛ ʟᴀᴛᴇɴᴄʏ"),
            BotCommand("queue", "📋 ᴠɪᴇᴡ ᴛᴀꜱᴋ ǫᴜᴇᴜᴇ"),
            BotCommand("reset", "♻️ ʀᴇꜱᴇᴛ ꜱᴇᴛᴛɪɴɢꜱ"),
            BotCommand("restart", "🔄 ʀᴇʙᴏᴏᴛ ᴛʜᴇ ʙᴏᴛ"),
            BotCommand("rmaudio", "✂️ ʀᴇᴍᴏᴠᴇ ᴀᴜᴅɪᴏ ᴛʀᴀᴄᴋꜱ"),
            BotCommand("rmchat", "❌ ʀᴇᴍᴏᴠᴇ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ ᴄʜᴀᴛ"),
            BotCommand("rmstream", "✂️ ʀᴇᴍᴏᴠᴇ ꜱᴛʀᴇᴀᴍꜱ"),
            BotCommand("rmsub", "✂️ ʀᴇᴍᴏᴠᴇ ꜱᴜʙᴛɪᴛʟᴇ ᴛʀᴀᴄᴋꜱ"),
            BotCommand("rmsudo", "➖ ʀᴇᴍᴏᴠᴇ ꜱᴜᴅᴏ ᴏᴘᴇʀᴀᴛᴏʀ"),
            BotCommand("sample", "🎞 ɢᴇɴᴇʀᴀᴛᴇ ᴘʀᴇᴠɪᴇᴡ ꜱᴀᴍᴘʟᴇ"),
            BotCommand("set_thumb", "🖼 ꜱᴇᴛ ᴀᴜᴛᴏ ꜰʜᴅ ᴄᴏᴠᴇʀ ᴛʜᴜᴍʙ"),
            BotCommand("setthumb", "🖼 ꜱᴇᴛ ᴀᴜᴛᴏ ꜰʜᴅ ᴄᴏᴠᴇʀ ᴛʜᴜᴍʙ"),
            BotCommand("settings", "⚙️ ᴍᴀɴᴀɢᴇ ꜱᴇᴛᴛɪɴɢꜱ"),
            BotCommand("sh", "💻 ᴇxᴇᴄᴜᴛᴇ ꜱʜᴇʟʟ (ᴏᴡɴᴇʀ)"),
            BotCommand("speedtest", "🚀 ɴᴇᴛᴡᴏʀᴋ ꜱᴘᴇᴇᴅ ᴛᴇꜱᴛ"),
            BotCommand("ss", "📸 ᴄᴀᴘᴛᴜʀᴇ ꜱᴄʀᴇᴇɴꜱʜᴏᴛꜱ"),
            BotCommand("start", "⚡ ꜱᴛᴀʀᴛ & ᴄʜᴇᴄᴋ ꜱᴛᴀᴛᴜꜱ"),
            BotCommand("stats", "📊 ᴇɴɢɪɴᴇ ꜱᴛᴀᴛɪꜱᴛɪᴄꜱ"),
            BotCommand("status", "🔥 ꜱᴇʀᴠᴇʀ ꜱᴛᴀᴛᴜꜱ"),
            BotCommand("streams", "✂️ ᴋᴇᴇᴘ/ʀᴇᴍᴏᴠᴇ ᴛʀᴀᴄᴋꜱ"),
            BotCommand("sub", "💬 ᴀᴅᴅ / ʙᴜʀɴ ꜱᴜʙᴛɪᴛʟᴇꜱ"),
            BotCommand("thumb", "👁 ᴠɪᴇᴡ ᴛʜᴜᴍʙɴᴀɪʟ & ꜰʜᴅ ᴛᴏɢɢʟᴇ"),
            BotCommand("unban", "✅ ᴜɴʙᴀɴ ᴀ ᴜꜱᴇʀ"),
            BotCommand("update", "📶 ᴘᴜʟʟ ʟᴀᴛᴇꜱᴛ ᴜᴘᴅᴀᴛᴇꜱ"),
            BotCommand("viewthumb", "👁 ᴠɪᴇᴡ ᴛʜᴜᴍʙɴᴀɪʟ & ꜰʜᴅ ᴛᴏɢɢʟᴇ"),
            BotCommand("vset", "🔍 ᴠɪᴇᴡ ᴜꜱᴇʀ ꜱᴇᴛᴛɪɴɢꜱ"),
            BotCommand("vupload", "🎬 ᴜᴘʟᴏᴀᴅ ʟᴏᴄᴀʟ ꜰɪʟᴇ ᴀꜱ ᴠɪᴅᴇᴏ"),
            BotCommand("watermark", "💧 ᴡᴀᴛᴇʀᴍᴀʀᴋ ꜱᴇᴛᴛɪɴɢꜱ"),
        ]
        # Normal users see only help-message commands
        await app.set_bot_commands(user_commands, scope=BotCommandScopeDefault())
        # Owner(s) see all A-Z commands
        for oid in owner:
            try:
                await app.set_bot_commands(owner_commands, scope=BotCommandScopeChat(chat_id=oid))
            except Exception as oe:
                LOGGER.warning(f"Failed setting owner commands for {oid}: {oe}")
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
