"""The rules of the skill, checked. Run from kit/: python -m pytest -q tests (aiogram >= 3.34, pytest-asyncio)."""

import sys
from datetime import datetime
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(KIT / "examples"))

import patterns
from aiogram import Bot, Dispatcher
from aiogram.client.session.base import BaseSession
from aiogram.methods import DeleteMessage, EditMessageText, GetMe, SendMessage
from aiogram.types import CallbackQuery, Chat, Message, Update, User
from demo_bot import Demo

from tgui import (
    Block,
    Button,
    Renderer,
    Row,
    Screen,
    Style,
    cancel,
    chosen,
    cycle,
    fallback_router,
    pager,
    paginate,
    reset_router,
    search,
    state,
    values,
)

# ---------- drawing ----------


def test_classic_rules_title_bold_values_mono_note_last():
    s = Screen("❕", "У вас нет доступа", [Block([Row("Ваш ID", 42, "🆔")])], "Передайте ID")
    assert Renderer(Style.CLASSIC).text(s) == (
        "❕ <b>У вас нет доступа</b>\n\n🆔 <b>Ваш ID:</b> <code>42</code>\n\n<blockquote>Передайте ID</blockquote>"
    )


def test_modern_draws_a_tree_drops_row_emoji_and_uses_custom_emoji():
    r = Renderer(Style.MODERN, icons={"⚙": "111"})
    text = r.text(Screen("⚙️", "Настройки", [Block([Row("Язык", "RU", "🌐"), Row("Тема", "Тёмная"), Row("Звук", "Вкл")])]))
    assert text.startswith('<tg-emoji emoji-id="111">⚙️</tg-emoji> <b>Настройки</b>')
    assert "┏ <b>Язык:</b>" in text and "┣ <b>Тема:</b>" in text and "┗ <b>Звук:</b>" in text
    assert "🌐" not in text  # as few emoji as possible


def test_a_lone_parameter_is_not_a_tree():
    assert "┏" not in Renderer(Style.MODERN).text(Screen("", "X", [Block([Row("A", 1)])]))


def test_empty_value_says_not_set_never_none():
    text = Renderer().text(Screen("", "X", [Block([Row("A", None), Row("B", "")])]))
    assert "None" not in text and text.count("Не установлено") == 2


def test_values_are_escaped():
    assert "&lt;b&gt;" in Renderer().text(Screen("", "X", [Block([Row("A", "<b>")])]))


def test_modern_button_gets_a_custom_icon_and_a_bare_label():
    b = Renderer(Style.MODERN, icons={"⬅": "222"}).keyboard(Screen("", "X", buttons=[cancel("s"), [Button("Назад", "s:back", "⬅️")]]))
    back = b.inline_keyboard[1][0]
    assert back.text == "Назад" and back.icon_custom_emoji_id == "222"
    assert b.inline_keyboard[0][0].text == "✖️ Отмена"  # unknown to the pack: the standard emoji stays


def test_state_line_and_separator():
    assert values("#K7M2PX", "@name", 345) == "#K7M2PX • @name • 345"
    assert values("a", None, "", "b") == "a • b"
    text = Renderer().text(Screen("", "X", lead=state("🟢", "@bot", None, 12)))
    assert "🟢 <code>@bot</code> • <code>12</code>" in text


def test_chosen_and_filter_cycle():
    assert chosen("Все", True) == "✅ Все" and chosen("Все", False) == "Все"
    opts = [("👥 Все", 10), ("🟢 В сети", 3)]
    assert cycle(opts, 0) == "👥 Все (10)" and cycle(opts, 1) == "🟢 В сети (3)" and cycle(opts, 2) == "👥 Все (10)"


# ---------- lists ----------


def test_ten_per_page_and_pages_go_round():
    items = list(range(23))
    assert paginate(items, 0) == (list(range(10)), 0, 3)
    assert paginate(items, -1)[1] == 2  # ⬅️ on the first page opens the last one
    assert paginate(items, 3)[1] == 0  # ➡️ on the last page opens the first one
    assert len(paginate(items, 2)[0]) == 3


def test_no_pager_when_everything_fits():
    assert pager("x", 0, 1) == []
    row = pager("x", 5, 10)[0]
    assert [b.data for b in row] == ["x:page:-1", "x:pages", "x:page:1"] and row[1].text == "6 / 10"


def test_every_pattern_keeps_the_limits():
    for name, build in patterns.PATTERNS:
        screen = build()
        values_rows = [row for row in screen.buttons if row[0].data.startswith(("user:@", "pick:@"))]
        assert len(values_rows) <= 10, name
        assert all(len(row) <= 8 for row in screen.buttons), name  # Telegram drops more, silently
        assert sum(map(len, screen.buttons)) <= 100, name
        for style in Style:
            Renderer(style).text(screen)  # draws in both styles


def test_input_screens_have_cancel():
    for build in (patterns.ask_text, patterns.ask_file):
        assert build().buttons[-1][0].data.endswith(":cancel")


def test_examples_md_is_up_to_date():
    md = (KIT.parent / "reference" / "examples.md").read_text("utf-8")
    assert md == patterns.markdown(), "run: python kit/examples/patterns.py > reference/examples.md"


# ---------- behaviour (aiogram, a fake Telegram) ----------


class FakeTelegram(BaseSession):
    def __init__(self):
        super().__init__()
        self.calls = []
        self.next_id = 1000

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        if isinstance(method, GetMe):
            return User(id=1, is_bot=True, first_name="demo", username="demo_bot")
        if isinstance(method, (SendMessage, EditMessageText)):
            self.next_id += isinstance(method, SendMessage)
            mid = getattr(method, "message_id", None) or self.next_id
            return Message(message_id=mid, date=datetime.now(), chat=Chat(id=method.chat_id, type="private"), text=method.text)
        return True

    async def stream_content(self, *a, **k):
        raise NotImplementedError

    async def close(self):
        pass

    def last_text(self):
        return [c for c in self.calls if isinstance(c, (SendMessage, EditMessageText))][-1].text


ME = User(id=77, is_bot=False, first_name="Test")
CHAT = Chat(id=77, type="private")


@pytest.fixture
def world():
    tg = FakeTelegram()
    bot = Bot("42:" + "x" * 35, session=tg)
    demo = Demo(bot)
    dp = Dispatcher()
    dp.include_router(reset_router(demo.screen, demo.menu, demo.named))
    dp.include_router(demo.router())
    dp.include_router(fallback_router(demo.screen, demo.menu, demo.named))
    n = iter(range(1, 10_000))

    async def say(text, **kind):  # kind: a sticker, a photo … instead of a text
        msg = Message(message_id=next(n), date=datetime.now(), chat=CHAT, from_user=ME, text=text, **kind)
        await dp.feed_update(bot, Update(update_id=next(n), message=msg))

    async def press(data):
        screen = Message(message_id=demo.screen.refs.get(77, 1), date=datetime.now(), chat=CHAT, from_user=ME, text="x")
        call = CallbackQuery(id=str(next(n)), from_user=ME, chat_instance="c", data=data, message=screen)
        await dp.feed_update(bot, Update(update_id=next(n), callback_query=call))

    return tg, demo, say, press


async def test_one_message_is_edited_and_input_is_deleted(world):
    tg, _, say, press = world
    await say("/start")
    await press("users:open")
    await press("users:page:1")
    sent = [c for c in tg.calls if isinstance(c, SendMessage)]
    assert len(sent) == 1  # one screen-message, every step edits it
    assert any(isinstance(c, DeleteMessage) for c in tg.calls)  # the /start command is removed
    assert "2 / 3" in str([c for c in tg.calls if isinstance(c, EditMessageText)][-1].reply_markup)


async def test_cancel_drops_the_whole_action_and_returns(world):
    tg, demo, say, press = world
    await say("/start")
    await press("name:ask")
    assert "✖️ Отмена" in str([c for c in tg.calls if isinstance(c, EditMessageText)][-1].reply_markup)
    await press("name:cancel")
    await say("Новое имя")  # after Отмена this is unexpected input: the menu, nothing saved
    assert demo.names.get(77) is None
    assert "Главное меню" in tg.last_text()


async def test_menu_command_in_the_middle_stops_the_chain(world):
    _, demo, say, press = world
    await say("/start")
    await press("name:ask")
    await say("/menu")
    await say("Имя")
    assert demo.names.get(77) is None  # the waiting step is gone


async def test_unknown_command_opens_the_menu(world):
    tg, demo, say, press = world
    await say("/start")
    await press("name:ask")
    await say("/whatever")
    await say("Имя")
    assert demo.names.get(77) is None and "Главное меню" in tg.last_text()


async def test_typed_value_is_saved_and_shown(world):
    tg, demo, say, press = world
    await say("/start")
    await press("name:ask")
    await say("Склад №2")
    assert demo.names[77] == "Склад №2"
    assert "<code>Склад №2</code>" in tg.last_text()  # the current value right away


async def test_filter_goes_round_and_reopens_on_the_first_page(world):
    _, demo, say, press = world
    await say("/start")
    await press("users:open")
    await press("users:page:1")
    await press("users:filter")
    assert demo.view[77] == {"page": 0, "filter": 1}
    await press("users:filter")
    assert demo.view[77]["filter"] == 0


def test_search_only_with_more_than_a_page():
    assert search("list", "", 10) == []
    assert [b.icon for b in search("list", "", 11)[0]] == ["🔎"]
    assert [b.icon for b in search("list", "ab", 1)[0]] == ["🔎", "✖️"]  # a search on: to change or clear it


async def test_wrong_kind_of_input_on_a_step_says_so_and_the_step_stays(world):
    from aiogram.types import Sticker

    tg, demo, say, press = world
    await say("/start")
    await press("name:ask")
    sticker = Sticker(file_id="s", file_unique_id="s", type="regular", width=1, height=1, is_animated=False,
                      is_video=False)
    await say(None, sticker=sticker)  # a sticker where a text is awaited
    assert "❌ Неверный ввод" in tg.last_text() and "Название" in tg.last_text()
    await say("Новое имя")  # the step is still on
    assert demo.names.get(77) == "Новое имя"


def test_modern_buttons_are_coloured_by_their_sign():
    cases = [("➕", "", "success"), ("🟢", "", "success"), ("🗑", "", "danger"), ("⚪️", "", None), ("🗑", "none", None), ("✅", "danger", "danger")]
    screen = Screen("⚙️", "T", buttons=[[Button("x", "x:y", icon, color=color or None)] for icon, color, _ in cases])
    rows = Renderer(Style.MODERN).keyboard(screen).inline_keyboard
    assert [row[0].style for row in rows] == [want for *_, want in cases]
    assert Renderer(Style.CLASSIC).keyboard(screen).inline_keyboard[0][0].style is None
