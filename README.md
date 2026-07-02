"""
Handles the "✅ Verify" button users press after joining required channels.
"""
from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from handlers.users.deeplink import deliver_anime
from keyboards.user_kb import main_menu_kb, subscription_kb
from services.subscription import get_unsubscribed_channels

router = Router(name="subscription")


@router.callback_query(lambda c: c.data == "verify_sub")
async def verify_subscription(callback: CallbackQuery, state: FSMContext) -> None:
    missing = await get_unsubscribed_channels(callback.bot, callback.from_user.id)
    if missing:
        await callback.answer("❌ Siz hali barcha kanallarga obuna bo'lmadingiz!", show_alert=True)
        await callback.message.edit_reply_markup(reply_markup=subscription_kb(missing))
        return

    data = await state.get_data()
    pending_action = data.get("pending_action")
    pending_anime_id = data.get("pending_anime_id")
    if pending_action and pending_anime_id:
        await state.update_data(pending_action=None, pending_anime_id=None)

    await callback.answer("✅ Obuna tasdiqlandi!", show_alert=True)
    await callback.message.delete()

    if pending_action and pending_anime_id:
        # User came from a "Tomosha qilish"/"Yuklash" button under a channel
        # post — now that they're subscribed, deliver that anime right away
        # instead of just showing the main menu.
        await deliver_anime(callback.bot, callback.from_user.id, pending_anime_id, pending_action)
    else:
        await callback.message.answer(
            "🎉 Tabriklaymiz! Endi botdan to'liq foydalanishingiz mumkin.",
            reply_markup=main_menu_kb(),
        )
