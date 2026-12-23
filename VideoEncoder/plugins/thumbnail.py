import logging
from cbgram import Client, filters
from cbgram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from ..utils.database.access_db import db
from ..utils.helper import check_chat, StyledButton
from ..utils.ui import card, sc, title_only

LOGGER = logging.getLogger(__name__)


@Client.on_message(filters.command(["thumb", "viewthumb"]))
async def view_thumb_command(client, message):
    if not await check_chat(message, chat='Both'):
        return
    try:
        user_id = message.from_user.id
        thumbnail = await db.get_thumbnail(user_id)
        fhd_enabled = bool(await db.get_fhd_cover(user_id))
        buttons = [
            [
                StyledButton("ꜱᴇᴛ ᴛʜᴜᴍʙɴᴀɪʟ", callback_data="set_thumb", style="success"),
                StyledButton("ᴅᴇʟᴇᴛᴇ ᴛʜᴜᴍʙɴᴀɪʟ", callback_data="del_thumb", style="danger")
            ],
            [
                StyledButton(
                    "ꜰʜᴅ ᴄᴏᴠᴇʀ: ᴏɴ ✅" if fhd_enabled else "ꜰʜᴅ ᴄᴏᴠᴇʀ: ᴏꜰꜰ",
                    callback_data="toggle_fhd_cover",
                    style="primary"
                )
            ]
        ]
        if thumbnail:
            await message.reply_photo(
                photo=thumbnail,
                caption=card(
                    "your custom thumbnail",
                    rows=[("fhd cover", "ON (1920x1080)" if fhd_enabled else "OFF")],
                    icon="🖼"
                ),
                reply_markup=InlineKeyboardMarkup(buttons)
            )
        else:
            await message.reply_text(
                card(
                    "no custom thumbnail set",
                    rows=[
                        ("how to", "send an image, or reply to one with /setthumb"),
                        ("fhd cover", "ON (1920x1080)" if fhd_enabled else "OFF"),
                    ],
                    icon="❌"
                ),
                reply_markup=InlineKeyboardMarkup(buttons)
            )
    except Exception as e:
        LOGGER.error(f"Error in view_thumb_command: {e}")
        await message.reply_text(card("something went wrong", rows=[("error", e)], icon="❌"))


@Client.on_message(filters.command(["setthumb", "set_thumb"]))
async def set_thumb_command(client, message):
    if not await check_chat(message, chat='Both'):
        return
    try:
        user_id = message.from_user.id
        photo = None
        if message.photo:
            photo = message.photo
        elif message.reply_to_message and message.reply_to_message.photo:
            photo = message.reply_to_message.photo

        if photo:
            await db.set_thumbnail(user_id, photo.file_id)
            await message.reply_text(title_only("yosh!! custom thumbnail saved (auto fhd cover ready)", "✅"))
        else:
            await message.reply_text(card("custom thumbnail", rows=[("how to", "reply to a photo with /setthumb")], icon="🖼"))
    except Exception as e:
        LOGGER.error(f"Error in set_thumb_command: {e}")
        await message.reply_text(card("something went wrong", rows=[("error", e)], icon="❌"))


@Client.on_message(filters.command(["delthumb", "del_thumb"]))
async def del_thumb_command(client, message):
    if not await check_chat(message, chat='Both'):
        return
    try:
        user_id = message.from_user.id
        thumb = await db.get_thumbnail(user_id)
        if thumb:
            await db.set_thumbnail(user_id, None)
            await message.reply_text(title_only("your saved thumbnail has been removed", "✅"))
        else:
            await message.reply_text(title_only("you do not have any saved thumbnail to delete", "⚠️"))
    except Exception as e:
        LOGGER.error(f"Error in del_thumb_command: {e}")
        await message.reply_text(card("something went wrong", rows=[("error", e)], icon="❌"))


@Client.on_callback_query(filters.regex("^(set_thumb|del_thumb|toggle_fhd_cover)$"))
async def thumb_cb_handler(client, query: CallbackQuery):
    if not query.message or not query.from_user:
        return
    _auth_msg = type('_AuthMsg', (), {'chat': query.message.chat, 'from_user': query.from_user})()
    if not await check_chat(_auth_msg, chat='Both'):
        await query.answer('Not authorized.', show_alert=True)
        return
    data = query.data
    user_id = query.from_user.id

    try:
        if data == "set_thumb":
            await query.answer(sc("please send an image now"), show_alert=False)
            await query.message.reply_text(
                title_only("send me a photo to set as your custom thumbnail", "🖼")
            )
        elif data == "del_thumb":
            thumb = await db.get_thumbnail(user_id)
            if thumb:
                await db.set_thumbnail(user_id, None)
                await query.answer(sc("thumbnail deleted!"), show_alert=True)
                msg_text = title_only("your saved thumbnail has been removed", "✅")
            else:
                await query.answer(sc("no saved thumbnail!"), show_alert=True)
                msg_text = title_only("you do not have any saved thumbnail to delete", "⚠️")

            try:
                await query.message.edit_text(msg_text)
            except Exception:
                try:
                    await client.send_message(chat_id=user_id, text=msg_text)
                except Exception:
                    pass
        elif data == "toggle_fhd_cover":
            curr = bool(await db.get_fhd_cover(user_id))
            new_state = not curr
            await db.set_fhd_cover(user_id, new_state)
            await query.answer(sc(f"fhd cover {'enabled' if new_state else 'disabled'}!"), show_alert=True)
            buttons = [
                [
                    StyledButton("ꜱᴇᴛ ᴛʜᴜᴍʙɴᴀɪʟ", callback_data="set_thumb", style="success"),
                    StyledButton("ᴅᴇʟᴇᴛᴇ ᴛʜᴜᴍʙɴᴀɪʟ", callback_data="del_thumb", style="danger")
                ],
                [
                    StyledButton(
                        "ꜰʜᴅ ᴄᴏᴠᴇʀ: ᴏɴ ✅" if new_state else "ꜰʜᴅ ᴄᴏᴠᴇʀ: ᴏꜰꜰ",
                        callback_data="toggle_fhd_cover",
                        style="primary"
                    )
                ]
            ]
            try:
                await query.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(buttons))
            except Exception:
                pass
    except Exception as e:
        LOGGER.error(f"Error in thumb_cb_handler for {data}: {e}")
        try:
            await query.answer(sc(f"error: {str(e)}"), show_alert=True)
        except Exception:
            pass


@Client.on_message(filters.photo & filters.private)
async def save_photo_thumb(client, message):
    if not await check_chat(message, chat='Both'):
        return
    try:
        user_id = message.from_user.id
        file_id = message.photo.file_id
        caption = (message.caption or "").strip().lower()
        replied_text = (message.reply_to_message.text or "") if message.reply_to_message else ""

        if caption in ["/thumb", "/setthumb"] or sc("send me a photo to set as your custom thumbnail") in replied_text:
            await db.set_thumbnail(user_id, file_id)
            await message.reply_text(title_only("yosh!! custom thumbnail saved (auto fhd cover ready)", "✅"))
    except Exception as e:
        LOGGER.error(f"Error in save_photo_thumb: {e}")
        await message.reply_text(card("something went wrong", rows=[("error", e)], icon="❌"))
