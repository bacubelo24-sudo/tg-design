"""The behaviour every bot shares, for aiogram 3: one screen-message, tidy chat, reset and cancel.

  OneScreen        keeps ONE bot message per chat and changes it in place; deletes what the person typed
  reset_router     /start, /menu and ANY unknown command stop the current chain of actions and open the menu
  fallback_router  anything nobody expected (text, file, old button) → the main menu
  ask / cancel     a step that waits for typed data or a file remembers where it was started from;
                   «✖️ Отмена» drops the whole action (nothing saved) and returns there

Order: dp.include_router(reset_router(...)) FIRST — its handlers match in every FSM state, so a command
always wins over a half-done action; your routers next; fallback_router(...) LAST.
"""

from collections.abc import Awaitable, Callable

from dataclasses import replace

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .screen import Renderer, Screen

Build = Callable[[int, FSMContext], Awaitable[Screen]]  # (chat_id, state) → a screen
Named = Callable[[str, int, FSMContext], Awaitable[Screen]]  # (name, chat_id, state) → a screen


class OneScreen:
    """One message per chat: every step edits it. A new message only when there is none or it is gone.

    `refs` maps chat_id → message_id. In memory by default; pass a dict-like backed by your database
    so a restart does not leave the old screen behind.
    """

    def __init__(self, bot, renderer: Renderer, refs: dict | None = None):
        self.bot = bot
        self.r = renderer
        self.refs = {} if refs is None else refs

    async def show(self, chat_id: int, screen: Screen) -> int:
        text, kb = self.r.text(screen), self.r.keyboard(screen)
        ref = self.refs.get(chat_id)
        if ref:
            try:
                await self.bot.edit_message_text(text=text, chat_id=chat_id, message_id=ref, reply_markup=kb, parse_mode="HTML")
                return ref
            except TelegramBadRequest as e:
                if "not modified" in str(e):
                    return ref
                # deleted by the person, or too old to edit: send a new one below
        sent = await self.bot.send_message(chat_id, text, reply_markup=kb, parse_mode="HTML")
        self.refs[chat_id] = sent.message_id
        return sent.message_id

    async def fresh(self, chat_id: int, screen: Screen) -> int:
        """The screen goes to the bottom of the chat (after /start): the old one is removed."""
        ref = self.refs.pop(chat_id, None)
        if ref:
            await self.tidy(chat_id, ref)
        return await self.show(chat_id, screen)

    async def tidy(self, chat_id: int, message_id: int) -> None:
        """Remove what the person typed, a command, a service message. Never fails."""
        try:
            await self.bot.delete_message(chat_id, message_id)
        except TelegramBadRequest:
            pass


WRONG = "❌ Неверный ввод"


async def ask(state: FSMContext, waiting, started_from: str, asking: str | None = None, **draft) -> None:
    """Enter a step that waits for typed data or a file. `started_from` is where «Отмена» returns; `asking` — the
    name of this step's screen (for `named`): input of the wrong kind shows it again with «❌ Неверный ввод»."""
    await state.set_state(waiting)
    await state.update_data(started_from=started_from, asking=asking, **draft)


def reset_router(screen: OneScreen, menu: Build, named: Named) -> Router:
    """/start, /menu, unknown commands and «✖️ Отмена» — the same in every bot.

    menu(chat_id, state)         → the main menu Screen
    named(name, chat_id, state)  → the Screen called `name` (where an action was started from)
    """
    r = Router(name="tgui-reset")

    @r.message(Command("start", "menu"))
    async def to_menu(message: Message, state: FSMContext) -> None:
        await state.clear()  # the whole previous chain stops here
        await screen.tidy(message.chat.id, message.message_id)
        await screen.fresh(message.chat.id, await menu(message.chat.id, state))

    @r.message(F.text.startswith("/"))
    async def unknown(message: Message, state: FSMContext) -> None:
        await state.clear()
        await screen.tidy(message.chat.id, message.message_id)
        await screen.show(message.chat.id, await menu(message.chat.id, state))

    @r.callback_query(F.data.endswith(":cancel"))
    async def cancelled(call: CallbackQuery, state: FSMContext) -> None:
        where = (await state.get_data()).get("started_from")
        await state.clear()  # nothing typed so far is kept
        await call.answer()
        chat = call.message.chat.id
        await screen.show(chat, await named(where, chat, state) if where else await menu(chat, state))

    return r


def fallback_router(screen: OneScreen, menu: Build, named: Named | None = None) -> Router:
    """Include LAST. Anything nobody expected (text, file, contact, sticker):
    - on a step that waits for input (`ask(..., asking=…)` and `named` given) — the same step again, «❌ Неверный
      ввод» before its hint; the step stays, nothing is processed or downloaded;
    - anywhere else — the main menu, the chain of actions stops.
    The person's message is removed. A hint like «Файл больше 20 МБ» is for a handler that DID expect that kind.
    """
    r = Router(name="tgui-fallback")

    @r.message()
    async def unexpected(message: Message, state: FSMContext) -> None:
        chat = message.chat.id
        await screen.tidy(chat, message.message_id)
        asking = (await state.get_data()).get("asking") if await state.get_state() else None
        if asking and named:
            step = await named(asking, chat, state)
            await screen.show(chat, replace(step, note=f"{WRONG}. {step.note}" if step.note else WRONG))
            return
        await state.clear()
        await screen.show(chat, await menu(chat, state))

    @r.callback_query()
    async def stale(call: CallbackQuery, state: FSMContext) -> None:
        """A button of a screen that is gone (after a restart or from an old message): just the menu."""
        await call.answer()
        await screen.show(call.message.chat.id, await menu(call.message.chat.id, state))

    return r
