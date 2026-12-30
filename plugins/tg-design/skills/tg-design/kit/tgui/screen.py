"""One screen, two looks. A screen says WHAT is shown; the style decides HOW.

Handlers never write HTML tags, tree signs or custom-emoji ids themselves: they build a Screen
and the Renderer draws it in the chosen style.

  classic  standard Telegram emoji, blocks separated by an empty line
  modern   as few emoji as possible, blocks drawn with ┏ ┣ ┗, emoji replaced by custom emoji
           (icons.json: standard emoji → custom emoji id of your pack; unknown ones stay standard)
"""

import re
import json
from dataclasses import dataclass, field
from enum import StrEnum
from html import escape
from pathlib import Path

from aiogram.types import CopyTextButton, InlineKeyboardButton, InlineKeyboardMarkup

from .symbols import ARROW, BACK, CANCEL, NEXT, SEP

# One meaning = one icon in every bot. Pick the custom emoji by its picture in the pack,
# not by the emoji Telegram attaches to the sticker (those often do not match).
ICONS: dict[str, str] = json.loads(Path(__file__).with_name("icons.json").read_text("utf-8"))

PAGE = 10  # value buttons on one page, in every list of every bot
TEXTS = {
    "ru": {"back": "Назад", "cancel": "Отмена", "next": "Продолжить", "empty": "Не установлено"},
    "en": {"back": "Back", "cancel": "Cancel", "next": "Continue", "empty": "Not set"},
}


class Style(StrEnum):
    CLASSIC = "classic"
    MODERN = "modern"


TURN_ON = re.compile(r"(?:Включить|Активировать|Turn on|Enable|Activate)\b")  # blue in the modern style
DOTS = re.compile("[🟢⚪]\ufe0f?")  # on/off marks: on a modern button the colour says it


@dataclass(frozen=True)
class Row:
    """"Label: value". A list value is shown under the label, a line each (quote=True: in a blockquote)."""

    label: str
    value: object
    icon: str = ""  # classic only; the modern style drops row icons (as few emoji as possible)
    quote: bool = True


@dataclass(frozen=True)
class Subject:
    """Who or what the screen is about: name (ID) → #CODE. Each part is copied by a tap."""

    name: str
    id: object
    tail: str


@dataclass(frozen=True)
class State:
    """A state line: a status sign, then values each copied by a tap — 🟢 -100… • Name • 42."""

    emoji: str
    parts: tuple = ()


def state(emoji: str, *parts: object) -> State:
    """Build a State line. None and "" parts are dropped, so an unknown value simply disappears."""
    return State(emoji, tuple(p for p in parts if p is not None and p != ""))


@dataclass(frozen=True)
class Block:
    """Parameters that belong together. The title is optional."""

    rows: list
    title: str = ""


@dataclass(frozen=True)
class Button:
    text: str
    data: str = ""  # callback data; or one of url and copy
    icon: str = ""
    color: str | None = None  # primary | success | danger | none; empty in the modern style: by the sign (Renderer._tone)
    url: str = ""
    copy: str = ""  # a press puts this text into the clipboard; the bot does not hear about it


@dataclass(frozen=True)
class Screen:
    icon: str
    title: str
    blocks: list = field(default_factory=list)
    note: str = ""  # the description of the section: a quote at the very bottom
    buttons: list = field(default_factory=list)
    html: str = ""  # ready HTML written by a person (a broadcast), shown as it is
    subject: Subject | None = None  # on the line of the title
    lead: object = ""  # one line right under the title: a State or a mono value


# ---------- standard rows of buttons ----------


def paginate(items: list, number: int) -> tuple[list, int, int]:
    """The part to show, its page number and the number of pages. Goes round in both directions."""
    pages = max(1, -(-len(items) // PAGE))
    number %= pages
    return items[number * PAGE :][:PAGE], number, pages


def search(step: str, query: str, count: int, label: str = "Поиск", reset: str = "Сбросить поиск") -> list[list[Button]]:
    """🔎 Поиск — only where there is something to look for: more than a page (PAGE) of records, or a search already
    on (then ✖️ Сбросить поиск next to it). Ten or fewer are all in sight: no row at all."""
    if not query and count <= PAGE:
        return []
    return [[Button(label, f"{step}:search", "🔎"), *([Button(reset, f"{step}:unsearch", "✖️")] if query else [])]]


def pager(step: str, number: int, pages: int, choose: bool = True) -> list[list[Button]]:
    """⬅️ 1 / 10 ➡️, or nothing when everything fits on one page.

    The arrows carry a shift (-1 / +1), not a page number, so every tap of a quick series counts.
    The middle button opens «Выбор страницы» (all pages as buttons, the current one with ✅).
    """
    if pages < 2:
        return []
    middle = Button(f"{number + 1} / {pages}", f"{step}:pages" if choose else f"{step}:noop")
    return [[Button("", f"{step}:page:-1", BACK), middle, Button("", f"{step}:page:1", NEXT)]]


def page_choice(step: str, number: int, pages: int, per_row: int = 5) -> list[list[Button]]:
    """«Выбор страницы»: every page a button, the current one marked ✅."""
    cells = [Button(("✅ " if i == number else "") + str(i + 1), f"{step}:goto:{i}") for i in range(pages)]
    return [cells[i : i + per_row] for i in range(0, len(cells), per_row)]


def back(step: str, lang: str = "ru") -> list[Button]:
    """The last row of every screen but the main menu: exactly one step back."""
    return [Button(TEXTS[lang]["back"], f"{step}:back", BACK)]


def cancel(step: str, lang: str = "ru") -> list[Button]:
    """Every screen that waits for typed data or a file: drops the whole action, nothing is saved."""
    return [Button(TEXTS[lang]["cancel"], f"{step}:cancel", CANCEL)]


def proceed(step: str, lang: str = "ru") -> list[Button]:
    """The next step of a multi-step action. ✅ never means "next", only "chosen"."""
    return [Button(TEXTS[lang]["next"], f"{step}:next", NEXT)]


def chosen(text: str, on: bool) -> str:
    """The chosen option: ✅ at the start of the label, nothing otherwise."""
    return f"✅ {text}" if on else text


def cycle(options: list[tuple[str, int]], current: int) -> str:
    """A filter that goes round on one button: «👥 Все (101)». options: (label, count)."""
    label, count = options[current % len(options)]
    return f"{label} ({count})"


def norm(emoji: str) -> str:
    """The icon map is keyed without the variation selector and the keycap mark."""
    return emoji.replace("️", "").replace("⃣", "")


# ---------- drawing ----------


class Renderer:
    def __init__(self, style: Style = Style.CLASSIC, lang: str = "ru", icons: dict | None = None):
        self.style = Style(style)
        self.empty = TEXTS[lang]["empty"]
        self.icons = ICONS if icons is None else icons

    @property
    def modern(self) -> bool:
        return self.style is Style.MODERN

    def _custom(self, emoji: str) -> str | None:
        return self.icons.get(norm(emoji)) if self.modern and emoji else None

    def icon(self, emoji: str) -> str:
        custom = self._custom(emoji)
        # the standard emoji inside stays as the fallback where custom emoji are not shown
        return f'<tg-emoji emoji-id="{custom}">{emoji}</tg-emoji>' if custom else emoji

    def value(self, value: object) -> str:
        """A value is mono; the separator • between its parts is not: <code>a</code> • <code>b</code>."""
        text = self.empty if value is None or value == "" else str(value)
        return SEP.join(f"<code>{escape(part)}</code>" for part in text.split(SEP))

    def _subject(self, s: Subject) -> str:
        return f"{self.value(s.name)} ({self.value(s.id)}) {ARROW} {self.value(s.tail)}"

    def _state(self, s: State) -> str:
        body = SEP.join(self.value(p) for p in s.parts)
        sign = self.icon(s.emoji) if s.emoji else ""
        return f"{sign} {body}".strip() if body else sign

    def _cell(self, value: object) -> str:
        return self._state(value) if isinstance(value, State) else self.value(value)

    def _row(self, row) -> str:
        if isinstance(row, Subject):
            return self._subject(row)
        if isinstance(row, State):
            return self._state(row)
        icon = f"{self.icon(row.icon)} " if row.icon and not self.modern else ""
        head = f"{icon}<b>{escape(row.label)}:</b>"
        if isinstance(row.value, list):
            if row.quote:
                return f"{head}\n<blockquote expandable>{escape(chr(10).join(map(str, row.value)))}</blockquote>"
            return "\n".join([head, *(self._cell(v) for v in row.value)])
        return f"{head} {self._cell(row.value)}"

    def _block(self, block: Block) -> str:
        lines = [self._row(r) for r in block.rows]
        head = [f"<b>{escape(block.title)}</b>"] if block.title else []
        if self.modern and len(lines) > 1:  # a lone parameter is not a tree
            last = len(lines) - 1
            first = "┣" if head else "┏"
            lines = [f"{'┗' if i == last else first if i == 0 else '┣'} {x}" for i, x in enumerate(lines)]
        return "\n".join(head + lines)

    def quote(self, text: str) -> str:
        return f"<blockquote>{escape(text)}</blockquote>"

    def text(self, screen: Screen) -> str:
        title = f"{self.icon(screen.icon)} <b>{escape(screen.title)}</b>" if screen.icon else f"<b>{escape(screen.title)}</b>"
        if screen.subject:
            title += f" {self._subject(screen.subject)}"
        if screen.lead:
            title += f"\n{self._cell(screen.lead)}"
        parts = [title, *(self._block(b) for b in screen.blocks)]
        if screen.html:
            parts.append(screen.html)
        if screen.note:
            parts.append(self.quote(screen.note))
        return "\n\n".join(parts)

    def _tone(self, b: Button) -> str | None:
        """Modern only: an action (add, save, turn on) — blue; active or chosen — green; delete, block — red; the rest — no
        colour. `color` wins."""
        if b.color:
            return None if b.color == "none" else b.color
        if self.style is not Style.MODERN:
            return None
        sign = (b.icon or b.text.partition(" ")[0]).replace("\ufe0f", "")
        if sign in ("➕", "💾", "✔") or TURN_ON.match(b.text):  # the label first: «🟢 Включить» is an action, «🟢 Name» a state
            return "primary"
        return "success" if sign in ("🟢", "🔔") or b.text.startswith("✅ ") else "danger" if sign in ("🗑", "🚫") else None

    def _button(self, b: Button) -> InlineKeyboardButton:
        # an arrow without a label keeps its emoji: Telegram does not accept an empty label
        icon, text = b.icon, b.text
        if self.style is Style.MODERN and text:
            first, _, rest = text.partition(" ")
            icon = DOTS.sub("", icon)
            text = f"{DOTS.sub('', first)} {rest}".strip() or text
        custom = self._custom(icon) if text else None
        label = text if custom else f"{icon} {text}".strip()
        does = {"url": b.url} if b.url else {"copy_text": CopyTextButton(text=b.copy)} if b.copy else {}
        does = does or {"callback_data": b.data}
        extra = {"style": tone} if (tone := self._tone(b)) else {}
        if custom:
            extra["icon_custom_emoji_id"] = custom
        return InlineKeyboardButton(text=label, **extra, **does)

    def keyboard(self, screen: Screen) -> InlineKeyboardMarkup | None:
        if not screen.buttons:
            return None
        return InlineKeyboardMarkup(inline_keyboard=[[self._button(b) for b in row] for row in screen.buttons])
