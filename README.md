# tg-design — оформление Telegram-ботов BAZA

Маркетплейс Claude Code с одним плагином `baza-tg-design`: утверждённые владельцем
правила оформления и поведения ботов BAZA (админ-бот, бот операторов, личные боты,
поддержка).

Что внутри: `plugins/baza-tg-design/skills/baza-tg-design/SKILL.md`. Это правила, а не код.
Движок экранов, компоненты (`Screen`, `Block`, `Row`, `Button`), списки, антифрод и
тесты контракта живут в коде ботов, на который ссылается скилл.

Источник правды — `.claude/skills/baza-tg-design/SKILL.md` в репозитории проекта.
Здесь копия: её обновляет `sh tools/sync-tg-skill.sh` из проекта. Руками здесь не правят.

Установка в Claude Code: маркетплейс `bacubelo24-sudo/tg-design`, плагин `baza-tg-design`.
