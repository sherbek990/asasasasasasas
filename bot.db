"""
/start command and main menu / help handlers.
"""
from aiogram import F, Router
from aiogram.filters import CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from handlers.users.deeplink import deliver_anime, parse_start_payload
from keyboards.user_kb import main_menu_kb
from services.subscription import get_unsubscribed_channels
from keyboards.user_kb import subscription_kb

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, state: FSMContext) -> None:
    pending = parse_start_payload(command.args)

    missing = await get_unsubscribed_channels(message.bot, message.from_user.id)
    if missing:
        if pending:
            action, anime_id = pending
            await state.update_data(pending_action=action, pending_anime_id=anime_id)
        await message.answer(
            "📛 Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:",
            reply_markup=subscription_kb(missing),
        )
        return

    if pending:
        action, anime_id = pending
        await deliver_anime(message.bot, message.chat.id, anime_id, action)
        return

    await message.answer(
        f"Salom, <b>{message.from_user.full_name}</b>! 👋\n\n"
        "Anime Bot'ga xush kelibsiz. Anime nomi yoki kodini yuborib qidirishni boshlang, "
        "yoki quyidagi tugmalardan foydalaning.",
        reply_markup=main_menu_kb(),
    )


@router.message(F.text == "ℹ️ Yordam")
async def help_handler(message: Message) -> None:
    await message.answer(
        "🤖 <b>Bot qo'llanmasi</b>\n\n"
        "🔍 Anime nomi yoki kodini yuboring — bot mos animeni topadi.\n"
        "💎 Topilgan animeni tomosha qilish uchun tugmani bosing.\n"
        "📥 Yuklash tugmasi orqali qismlarni yuklab olishingiz mumkin.\n"
        "👑 VIP bo'lim orqali premium imkoniyatlarga ega bo'ling."
    )


@router.message(F.text == "🔙 Asosiy menyu")
async def back_to_main_menu(message: Message) -> None:
    await message.answer("🏠 Asosiy menyu", reply_markup=main_menu_kb())
