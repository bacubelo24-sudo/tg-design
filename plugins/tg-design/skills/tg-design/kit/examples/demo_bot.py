"""A working bot that shows every rule in action. Run it with your own TEST bot:

    BOT_TOKEN=... python kit/examples/demo_bot.py          (needs aiogram >= 3.34)

What to try: /start; «👥 Пользователи» → pages ⬅️ 1 / 3 ➡️ (round), tap «1 / 3»; the filter goes round;
«✏️ Название» → type a name, or press «✖️ Отмена», or send /menu in the middle; «🎨 Стиль» switches
classic ↔ modern on the same screen. The token is read from the environment only — never put it in code.
"""

import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from aiogram import Bot, Dispatcher, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State as FsmState
from aiogram.fsm.state import StatesGroup
from aiogram.types import CallbackQuery, Message

from tgui import (
    Block,
    Button,
    OneScreen,
    Renderer,
    Row,
    Screen,
    Style,
    ask,
    back,
    cancel,
    cycle,
    fallback_router,
    page_choice,
    pager,
    paginate,
    reset_router,
    values,
)

PEOPLE = [(f"@user{i:02d}", i % 4 == 0, 300 - i * 9) for i in range(1, 26)]
FILTERS = [("👥 Все", None), ("🟢 В сети", True)]


class Typing(StatesGroup):
    name = FsmState()


class Demo:
    def __init__(self, bot: Bot):
        self.r = Renderer(Style.CLASSIC)
        self.screen = OneScreen(bot, self.r)
        self.names: dict[int, str] = {}  # what a person set: shown as the current value
        self.view: dict[int, dict] = {}  # page and filter per person (one opening of the list)

    # ---- screens ----
    async def menu(self, chat: int, state: FSMContext) -> Screen:
        style = "Современный" if self.r.modern else "Классический"
        return Screen("🏠", "Главное меню", [Block([Row("Название", self.names.get(chat)), Row("Стиль", style)])],
                      "Демонстрация правил оформления", [
                          [Button(f"Пользователи ({len(PEOPLE)})", "users:open", "👥")],
                          [Button("Название", "name:ask", "✏️"), Button("Стиль", "style:switch", "🎨")],
                      ])

    def users(self, chat: int) -> Screen:
        v = self.view.setdefault(chat, {"page": 0, "filter": 0})
        want = FILTERS[v["filter"]][1]
        shown = [p for p in PEOPLE if want is None or p[1] == want]
        part, v["page"], pages = paginate(shown, v["page"])
        counts = [(label, sum(1 for p in PEOPLE if f is None or p[1] == f)) for label, f in FILTERS]
        return Screen("👥", "Пользователи", [Block([Row("Всего", len(PEOPLE)), Row("Показано", len(shown))])],
                      "Нажатие на фильтр меняет список по кругу", [
                          [Button(cycle(counts, v["filter"]), "users:filter")],
                          *[[Button(values(name, acts), "users:noop", "🟢" if on else "")] for name, on, acts in part],
                          *pager("users", v["page"], pages),
                          back("users"),
                      ])

    def pages(self, chat: int) -> Screen:
        v = self.view[chat]
        want = FILTERS[v["filter"]][1]
        _, page, pages = paginate([p for p in PEOPLE if want is None or p[1] == want], v["page"])
        return Screen("📄", "Выбор страницы", buttons=[*page_choice("users", page, pages), back("pages")])

    def ask_name(self, chat: int) -> Screen:
        return Screen("✏️", "Название", [Block([Row("Сейчас", self.names.get(chat))])],
                      "Отправьте новое название одним сообщением, до 64 символов", [cancel("name")])

    async def named(self, name: str, chat: int, state: FSMContext) -> Screen:
        if name == "name":
            return self.ask_name(chat)
        return self.users(chat) if name == "users" else await self.menu(chat, state)

    # ---- handlers ----
    def router(self) -> Router:
        r = Router(name="demo")

        @r.callback_query(F.data == "users:open")
        async def open_users(call: CallbackQuery) -> None:
            await call.answer()
            await self.screen.show(call.message.chat.id, self.users(call.message.chat.id))

        @r.callback_query(F.data.startswith("users:page:"))
        async def turn(call: CallbackQuery) -> None:
            chat = call.message.chat.id
            self.view[chat]["page"] += int(call.data.rsplit(":", 1)[1])  # a shift: every tap counts
            await call.answer()
            await self.screen.show(chat, self.users(chat))

        @r.callback_query(F.data == "users:pages")
        async def pick_page(call: CallbackQuery) -> None:
            await call.answer()
            await self.screen.show(call.message.chat.id, self.pages(call.message.chat.id))

        @r.callback_query(F.data.startswith("users:goto:"))
        async def goto(call: CallbackQuery) -> None:
            chat = call.message.chat.id
            self.view[chat]["page"] = int(call.data.rsplit(":", 1)[1])
            await call.answer()
            await self.screen.show(chat, self.users(chat))

        @r.callback_query(F.data == "users:noop")
        async def person(call: CallbackQuery) -> None:
            await call.answer()  # a card would open here

        @r.callback_query(F.data == "users:filter")
        async def refilter(call: CallbackQuery) -> None:
            chat = call.message.chat.id
            v = self.view[chat]
            v["filter"], v["page"] = (v["filter"] + 1) % len(FILTERS), 0  # a new filter opens on page 1
            await call.answer()
            await self.screen.show(chat, self.users(chat))

        @r.callback_query(F.data.in_({"users:back", "pages:back"}))
        async def step_back(call: CallbackQuery, state: FSMContext) -> None:
            chat = call.message.chat.id
            await call.answer()
            # exactly one step: from «Выбор страницы» to the list, from the list to the menu
            await self.screen.show(chat, self.users(chat) if call.data == "pages:back" else await self.menu(chat, state))

        @r.callback_query(F.data == "style:switch")
        async def switch(call: CallbackQuery, state: FSMContext) -> None:
            self.r.style = Style.CLASSIC if self.r.modern else Style.MODERN
            await call.answer()
            await self.screen.show(call.message.chat.id, await self.menu(call.message.chat.id, state))

        @r.callback_query(F.data == "name:ask")
        async def want_name(call: CallbackQuery, state: FSMContext) -> None:
            await ask(state, Typing.name, started_from="menu", asking="name")
            await call.answer()
            await self.screen.show(call.message.chat.id, self.ask_name(call.message.chat.id))

        @r.message(Typing.name, F.text)
        async def got_name(message: Message, state: FSMContext) -> None:
            chat = message.chat.id
            await self.screen.tidy(chat, message.message_id)  # typed text never stays in the chat
            if len(message.text) > 64:  # the right kind of input, a wrong value: a hint, the step stays
                await self.screen.show(chat, Screen("✏️", "Название", [Block([Row("Сейчас", self.names.get(chat))])],
                                                    "Слишком длинно: не больше 64 символов", [cancel("name")]))
                return
            self.names[chat] = message.text
            await state.clear()
            await self.screen.show(chat, await self.menu(chat, state))  # the new value is visible at once

        return r


async def main() -> None:
    bot = Bot(os.environ["BOT_TOKEN"])
    demo = Demo(bot)
    dp = Dispatcher()
    dp.include_router(reset_router(demo.screen, demo.menu, demo.named))  # first
    dp.include_router(demo.router())
    dp.include_router(fallback_router(demo.screen, demo.menu, demo.named))  # last
    await dp.start_polling(bot, allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    asyncio.run(main())
