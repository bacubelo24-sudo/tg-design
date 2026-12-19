"""Reference screens: every standard pattern, built from tgui. The source of reference/examples.md.

    python kit/examples/patterns.py > reference/examples.md      (from the skill folder)

A new pattern goes to the END of PATTERNS (numbers are used to discuss changes). Content is neutral
on purpose: replace names, numbers and texts with the ones from your specification.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # kit/ — so `import tgui` works from anywhere

from tgui import (
    Block,
    Button,
    Renderer,
    Row,
    Screen,
    Style,
    Subject,
    back,
    cancel,
    chosen,
    cycle,
    page_choice,
    pager,
    paginate,
    proceed,
    search,
    state,
    values,
)

PEOPLE = [(f"@user{i:02d}", i in (1, 2, 5), 400 - i * 7) for i in range(1, 24)]
FILTER = [("👥 Все", 23), ("🧑‍💼 Сотрудники", 15), ("👑 Администраторы", 3)]


def no_access() -> Screen:
    """Сообщение, а не раздел: знак ❕, одно значение, пояснение цитатой."""
    return Screen("❕", "У вас нет доступа", [Block([Row("Ваш ID", 123456789, "🆔")])],
                  "Передайте ваш ID администратору для активации в системе")


def main_menu() -> Screen:
    """Корень: итог цифрами, разделы кнопками. Без «Назад»."""
    return Screen("🏠", "Главное меню", [Block([Row("Пользователей", 23), Row("В сети", 3)])],
                  "Выберите раздел", [
                      [Button("Пользователи (23)", "users:open", "👥")],
                      [Button("Настройки", "settings:open", "⚙️"), Button("Каналы", "chan:open", "💬")],
                  ])


def overview(page: int = 0) -> Screen:
    """Обзор списка: главное действие → вид (Подробнее, фильтр) → список → страницы → Назад."""
    part, page, pages = paginate(PEOPLE, page)
    rows = [[Button(values(f"#{name[1:].upper()}", name, acts), f"user:{name}", "🟢" if on else "")]
            for name, on, acts in part]
    return Screen("👥", "Пользователи", [Block([Row("Всего", 23), Row("В сети", 3)])],
                  "Список всех пользователей. Нажмите на человека, чтобы открыть карточку", [
                      [Button("Добавить", "users:add", "➕")],
                      [Button("Подробнее", "users:more", "👁"), Button(cycle(FILTER, 0), "users:filter")],
                      *rows,
                      *pager("users", page, pages),
                      back("users"),
                  ])


def page_pick() -> Screen:
    """Нажатие на «2 / 3»: все страницы кнопками, текущая с ✅."""
    return Screen("📄", "Выбор страницы", [Block([Row("Текущая", "2 / 3")])], "",
                  [*page_choice("users", 1, 3), back("users")])


def card() -> Screen:
    """Карточка объекта: перейти → показать → изменить → опасное → Назад."""
    return Screen("👤", "Пользователь", [
        Block([Row("Роль", "Сотрудник"), Row("Статус", state("🟢", "в сети"))]),
        Block([Row("Действий", 345), Row("Последнее", "2 часа назад")], "Активность"),
    ], "Карточка пользователя: роль, доступ и активность", [
        [Button("Открыть чат", url="https://t.me/example", icon="💬")],
        [Button("Подробнее", "user:more", "👁")],
        [Button("Изменить роль", "user:role", "✏️")],
        [Button("Заблокировать", "user:block", "🚫", color="danger")],
        back("user"),
    ], subject=Subject("@user01", 123456789, "#K7M2PX"))


def ask_text() -> Screen:
    """Ожидание ввода: текущее значение видно, «✖️ Отмена» отменяет действие целиком."""
    return Screen("✏️", "Изменить название", [Block([Row("Сейчас", "Главный канал")])],
                  "Отправьте новое название одним сообщением, до 64 символов", [cancel("rename")])


def ask_file() -> Screen:
    """Ожидание файла: ограничение видно заранее, «✖️ Отмена» на месте. Файл больше лимита — подсказка, шаг остаётся."""
    return Screen("📎", "Загрузка файла", [Block([Row("Файл", None), Row("Не больше", "20 МБ")])],
                  "Отправьте файл одним сообщением", [cancel("upload")])


def choice() -> Screen:
    """Выбор: список → всех/никого → страницы → поиск → Продолжить, Назад."""
    picked = {"@user02", "@user05"}
    part, page, pages = paginate(PEOPLE, 0)
    rows = [[Button(chosen(values(name, acts), name in picked), f"pick:{name}")] for name, _, acts in part]
    return Screen("👥", "Выбор пользователей", [Block([Row("Выбрано", f"{len(picked)} из 23")])],
                  "Отметьте, кому отправить", [
                      *rows,
                      [Button("Выбрать всех", "pick:all", "✅")],
                      *pager("pick", page, pages),
                      *search("pick", "", len(PEOPLE)),  # 23 people: more than a page — 🔎 is there
                      proceed("pick"),
                      back("pick"),
                  ])


def confirm() -> Screen:
    """Опасное действие переспрашивает. Безопасный ответ — «✖️ Отмена»."""
    return Screen("⚠️", "Удалить канал?", [Block([Row("Канал", state("🟢", -1001234567890, "Главный канал"))])],
                  "Канал пропадёт из списка, счётчики обнулятся", [
                      [Button("Удалить", "chan:delete:yes", "🗑", color="danger")],
                      cancel("chan"),
                  ])


def notice() -> Screen:
    """Уведомление администратору: ❕ заголовок, объект, цитатой — что система уже сделала, «✖️ Скрыть»."""
    return Screen("❕", "Слишком частые нажатия:", note="Показано предупреждение. Действия выполнены",
                  buttons=[[Button("Скрыть", "notice:hide", "✖️")]], subject=Subject("@user07", 123456789, "#Q4RT8N"))


def channel() -> Screen:
    """Канал связи (бот, группа): строка состояния `статус значение • название • счётчик`, тумблер, ♻️ Проверить, 🔄 Переустановить."""
    return Screen("💬", "Канал уведомлений", [
        Block([Row("Уведомления", "🔔 Включены")]),
        Block([Row("Бот", state("🟢", "@example_bot", "Уведомления", 1280))]),
        Block([Row("Утрачено", state("🗑", 0))]),
    ], "Куда бот отправляет уведомления. Проверьте канал после установки", [
        [Button("Перейти в бота", url="https://t.me/example_bot", icon="🤖")],
        [Button("Выключить", "chan:toggle", "🔕")],
        [Button("Проверить", "chan:check", "♻️"), Button("Переустановить", "chan:reinstall", "🔄")],
        back("chan"),
    ], lead=state("🟢", "@example_bot", 1280))


def secret(shown: bool = False) -> Screen:
    """The token is never drawn: only a masked tail."""
    key = Button("Скопировать токен", copy="<token>", icon="📋") if shown else Button("Показать токен", "bot:show", "👁")
    return Screen("🤖", "Бот", [Block([Row("Токен", "•••• 7xQa")])], "Токен виден только вам",
                  [[key], back("bot")])


def secret_shown() -> Screen:
    """Секрет не в тексте: «👁 Показать» превращается в «📋 Скопировать», копирует сам Telegram. При уходе с экрана кнопка снова обычная."""
    return secret(True)


PATTERNS = [
    ("Сообщение «нет доступа»", no_access),
    ("Главное меню", main_menu),
    ("Обзор со списком, фильтром и страницами", overview),
    ("Выбор страницы", page_pick),
    ("Карточка объекта", card),
    ("Ввод текста с отменой", ask_text),
    ("Загрузка файла с отменой", ask_file),
    ("Выбор нескольких", choice),
    ("Подтверждение опасного действия", confirm),
    ("Уведомление администратору", notice),
    ("Канал связи", channel),
    ("Секрет: показать → скопировать", secret_shown),
]


def keyboard_lines(screen: Screen, r: Renderer) -> list[str]:
    lines = []
    for row in r.keyboard(screen).inline_keyboard if screen.buttons else []:
        cells = []
        for b in row:
            mark = " ⟨custom⟩" if getattr(b, "icon_custom_emoji_id", None) else ""
            cells.append(f"[ {b.text}{mark} ]")
        lines.append(" ".join(cells))
    return lines


def markdown() -> str:
    out = ["# Образцы экранов", "",
           ("Собраны из `kit/examples/patterns.py` (не правь руками: `python kit/examples/patterns.py > "
            "reference/examples.md`). Для каждого — HTML сообщения в двух стилях и раскладка кнопок."),
           "`⟨custom⟩` — у кнопки иконка кастом-эмодзи (стиль modern).", ""]
    for n, (name, build) in enumerate(PATTERNS, 1):
        screen = build()
        out += [f"## {n}. {name}", ""]
        doc = (build.__doc__ or "").strip()
        if doc:
            out += [doc, ""]
        for style in Style:
            r = Renderer(style)
            out += [f"**{style.value}**", "", "```html", r.text(screen), "```", ""]
            kb = keyboard_lines(screen, r)
            if kb:
                out += ["```", *kb, "```", ""]
    return "\n".join(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(markdown(), end="")
