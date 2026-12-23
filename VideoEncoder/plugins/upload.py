from cbgram import Client, filters
from cbgram.errors.exceptions.bad_request_400 import MessageIdInvalid

from ..utils.helper import check_chat
from ..utils.ui import card, sc, title_only


@Client.on_message(filters.command('logs'))
async def logsup(client, message):
    if not await check_chat(message, chat='Sudo'):
        return
    file = 'VideoEncoder/utils/extras/logs.txt'
    caption = sc('#logs')
    try:
        await message.reply_document(file, caption=caption)
    except MessageIdInvalid:
        await message.reply(title_only('upload cancelled', '🚫'))
    except Exception as e:
        await message.reply(card('something went wrong', rows=[('error', e)], icon='❌'))
