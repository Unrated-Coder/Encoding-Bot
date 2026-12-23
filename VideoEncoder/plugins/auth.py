from cbgram import Client, filters

from .. import everyone, owner, sudo_users
from ..utils.database.access_db import db
from ..utils.helper import check_chat
from ..utils.ui import card, title_only


def _parse_id_tokens(raw: str) -> list:
    tokens = []
    for t in (raw or "").split():
        t = t.strip()
        if t.lstrip("-").isdigit() and t not in tokens:
            tokens.append(t)
    return tokens


def get_id(message):
    """Return explicit target user/chat ID from reply or command arg. Never defaults to chat.id."""
    if message.reply_to_message and message.reply_to_message.from_user:
        return int(message.reply_to_message.from_user.id)
    parts = (message.text or "").split(None, 1)
    if len(parts) >= 2:
        raw = parts[1].strip().split()[0]
        if raw.lstrip("-").isdigit():
            return int(raw)
    return None


@Client.on_message(filters.command('addchat'))
async def addchat(client, message):
    if not await check_chat(message, chat='Owner'):
        return
    user_id = get_id(message)
    if user_id is None:
        await message.reply_text(card('id required', rows=[('usage', '/addchat <user_or_chat_id> or reply to user')], icon='⚠️'))
        return
    tokens = _parse_id_tokens(await db.get_chat())
    if user_id in everyone or str(user_id) in tokens:
        await message.reply_text(title_only('this id is already in auth chats', 'ℹ️'))
        return
    tokens.append(str(user_id))
    await db.set_chat(' '.join(tokens))
    await message.reply_text(card('added to auth chats', rows=[('id', user_id)], icon='✅'))


@Client.on_message(filters.command('addsudo'))
async def addsudo(client, message):
    if not await check_chat(message, chat='Owner'):
        return
    user_id = get_id(message)
    if user_id is None:
        await message.reply_text(card('id required', rows=[('usage', '/addsudo <user_id> or reply to user')], icon='⚠️'))
        return
    tokens = _parse_id_tokens(await db.get_sudo())
    if user_id in sudo_users or str(user_id) in tokens:
        await message.reply_text(title_only('this id is already in sudo users', 'ℹ️'))
        return
    tokens.append(str(user_id))
    await db.set_sudo(' '.join(tokens))
    await message.reply_text(card('added to sudo users', rows=[('id', user_id)], icon='✅'))


@Client.on_message(filters.command('rmchat'))
async def rmchat(client, message):
    if not await check_chat(message, chat='Owner'):
        return
    user_id = get_id(message)
    if user_id is None:
        await message.reply_text(card('id required', rows=[('usage', '/rmchat <user_or_chat_id> or reply to user')], icon='⚠️'))
        return
    tokens = _parse_id_tokens(await db.get_chat())
    if str(user_id) in tokens:
        tokens.remove(str(user_id))
        await db.set_chat(' '.join(tokens))
        await message.reply_text(card('removed from auth chats', rows=[('id', user_id)], icon='🗑'))
    elif user_id in everyone:
        await message.reply_text(title_only('config env auth id cannot be removed here', '⚠️'))
    else:
        await message.reply_text(title_only('id is not in auth chats', '⚠️'))


@Client.on_message(filters.command(['rmsudo', 'delsudo']))
async def rmsudo(client, message):
    if not await check_chat(message, chat='Owner'):
        return
    user_id = get_id(message)
    if user_id is None:
        await message.reply_text(card('id required', rows=[('usage', '/rmsudo <user_id> or reply to user')], icon='⚠️'))
        return
    tokens = _parse_id_tokens(await db.get_sudo())
    if str(user_id) in tokens:
        tokens.remove(str(user_id))
        await db.set_sudo(' '.join(tokens))
        await message.reply_text(card('removed from sudo users', rows=[('id', user_id)], icon='🗑'))
    elif user_id in sudo_users:
        await message.reply_text(title_only('config env sudo id cannot be removed here', '⚠️'))
    else:
        await message.reply_text(title_only('id is not in sudo users', '⚠️'))


@Client.on_message(filters.command('sudolist'))
async def sudolist_cmd(client, message):
    if not await check_chat(message, chat='Sudo'):
        return
    db_ids = _parse_id_tokens(await db.get_sudo())
    env_ids = [str(x) for x in sudo_users]
    owner_ids = [str(x) for x in owner]
    rows = [
        ('owner (env)', ', '.join(owner_ids) if owner_ids else 'none'),
        ('sudo (env)', ', '.join(env_ids) if env_ids else 'none'),
        ('sudo (db)', ', '.join(db_ids) if db_ids else 'none'),
    ]
    await message.reply_text(card('sudo users list', rows=rows, note='remove db sudo using /rmsudo <id>', icon='👑'))


@Client.on_message(filters.command(['chatlist', 'authlist']))
async def chatlist_cmd(client, message):
    if not await check_chat(message, chat='Sudo'):
        return
    db_ids = _parse_id_tokens(await db.get_chat())
    env_ids = [str(x) for x in everyone]
    rows = [
        ('auth (env)', ', '.join(env_ids) if env_ids else 'none (public if db empty)'),
        ('auth (db)', ', '.join(db_ids) if db_ids else 'none'),
    ]
    await message.reply_text(card('authorized chats list', rows=rows, note='remove db chat using /rmchat <id>', icon='✅'))


@Client.on_message(filters.command('banlist'))
async def banlist_cmd(client, message):
    if not await check_chat(message, chat='Sudo'):
        return
    banned = await db.get_banned_user_ids()
    if not banned:
        await message.reply_text(title_only('no banned users found', '✅'))
        return
    rows = [('total', str(len(banned))), ('ids', ', '.join(str(x) for x in banned))]
    await message.reply_text(card('banned users list', rows=rows, note='unban using /unban <id>', icon='🚫'))
