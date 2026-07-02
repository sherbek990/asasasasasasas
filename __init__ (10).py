"""
Shared helper for delivering an anime to a user in their private chat with
the bot, after a deep link (t.me/<bot>?start=watch_<id> or
?start=download_<id>) was opened — either immediately (already subscribed)
or right after they pass the subscription check.

Used by handlers/users/start.py (on /start with a payload) and
handlers/users/subscription.py (after "✅ Tekshirish" succeeds).
"""
from aiogram import Bot

from database import requests as db
from keyboards.user_kb import episodes_kb

WATCH_PREFIX = "watch_"
DOWNLOAD_PREFIX = "download_"


def parse_start_payload(payload: str | None) -> tuple[str, int] | None:
    """Parse a /start deep-link payload into (action, anime_id), or None."""
    if not payload:
        return None
    if payload.startswith(WATCH_PREFIX):
        raw_id = payload[len(WATCH_PREFIX):]
        action = "watch"
    elif payload.startswith(DOWNLOAD_PREFIX):
        raw_id = payload[len(DOWNLOAD_PREFIX):]
        action = "download"
    else:
        return None

    if not raw_id.isdigit():
        return None
    return action, int(raw_id)


async def deliver_anime(bot: Bot, chat_id: int, anime_id: int, action: str) -> None:
    """Send the requested anime (episode list) straight into the private chat."""
    anime = await db.get_anime_by_id(anime_id)
    if not anime:
        await bot.send_message(chat_id, "⚠️ Anime topilmadi. Ehtimol o'chirilgan.")
        return

    await db.increment_search_count(anime.id)
    kb = episodes_kb(anime_id, anime.episodes_count, page=1)

    if action == "download":
        text = f"📥 <b>{anime.name}</b>\n\nYuklab olish uchun qism raqamini tanlang:"
    else:
        text = f"📺 <b>{anime.name}</b>\n\nQism tanlang:"

    await bot.send_message(chat_id, text, reply_markup=kb)
