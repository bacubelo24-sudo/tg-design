# Образцы экранов

Собраны из `kit/examples/patterns.py` (не правь руками: `python kit/examples/patterns.py > reference/examples.md`). Для каждого — HTML сообщения в двух стилях и раскладка кнопок.
`⟨custom⟩` — у кнопки иконка кастом-эмодзи (стиль modern).

## 1. Сообщение «нет доступа»

A message, not a section: important sign, one value, the explanation as a quote.

**classic**

```html
❕ <b>У вас нет доступа</b>

🆔 <b>Ваш ID:</b> <code>123456789</code>

<blockquote>Передайте ваш ID администратору для активации в системе</blockquote>
```

**modern**

```html
<tg-emoji emoji-id="6030563507299160824">❕</tg-emoji> <b>У вас нет доступа</b>

<b>Ваш ID:</b> <code>123456789</code>

<blockquote>Передайте ваш ID администратору для активации в системе</blockquote>
```

## 2. Главное меню

**classic**

```html
🏠 <b>Главное меню</b>

<b>Пользователей:</b> <code>23</code>
<b>В сети:</b> <code>3</code>

<blockquote>Выберите раздел</blockquote>
```

```
[ 👥 Пользователи (23) ]
[ ⚙️ Настройки ] [ 💬 Каналы ]
```

**modern**

```html
<tg-emoji emoji-id="5938537205847822613">🏠</tg-emoji> <b>Главное меню</b>

┏ <b>Пользователей:</b> <code>23</code>
┗ <b>В сети:</b> <code>3</code>

<blockquote>Выберите раздел</blockquote>
```

```
[ Пользователи (23) ⟨custom⟩ ]
[ Настройки ⟨custom⟩ ] [ Каналы ⟨custom⟩ ]
```

## 3. Обзор со списком, фильтром и страницами

Overview of a list: main action → view (details, filter) → list → pages → back.

**classic**

```html
👥 <b>Пользователи</b>

<b>Всего:</b> <code>23</code>
<b>В сети:</b> <code>3</code>

<blockquote>Список всех пользователей. Нажмите на человека, чтобы открыть карточку</blockquote>
```

```
[ ➕ Добавить ]
[ 👁 Подробнее ] [ 👥 Все (23) ]
[ 🟢 #USER01 • @user01 • 393 ]
[ 🟢 #USER02 • @user02 • 386 ]
[ #USER03 • @user03 • 379 ]
[ #USER04 • @user04 • 372 ]
[ 🟢 #USER05 • @user05 • 365 ]
[ #USER06 • @user06 • 358 ]
[ #USER07 • @user07 • 351 ]
[ #USER08 • @user08 • 344 ]
[ #USER09 • @user09 • 337 ]
[ #USER10 • @user10 • 330 ]
[ ⬅️ ] [ 1 / 3 ] [ ➡️ ]
[ ⬅️ Назад ]
```

**modern**

```html
<tg-emoji emoji-id="6032609071373226027">👥</tg-emoji> <b>Пользователи</b>

┏ <b>Всего:</b> <code>23</code>
┗ <b>В сети:</b> <code>3</code>

<blockquote>Список всех пользователей. Нажмите на человека, чтобы открыть карточку</blockquote>
```

```
[ Добавить ⟨custom⟩ ]
[ Подробнее ⟨custom⟩ ] [ 👥 Все (23) ]
[ 🟢 #USER01 • @user01 • 393 ]
[ 🟢 #USER02 • @user02 • 386 ]
[ #USER03 • @user03 • 379 ]
[ #USER04 • @user04 • 372 ]
[ 🟢 #USER05 • @user05 • 365 ]
[ #USER06 • @user06 • 358 ]
[ #USER07 • @user07 • 351 ]
[ #USER08 • @user08 • 344 ]
[ #USER09 • @user09 • 337 ]
[ #USER10 • @user10 • 330 ]
[ ⬅️ ] [ 1 / 3 ] [ ➡️ ]
[ Назад ⟨custom⟩ ]
```

## 4. Выбор страницы

**classic**

```html
📄 <b>Выбор страницы</b>

<b>Текущая:</b> <code>2 / 3</code>
```

```
[ 1 ] [ ✅ 2 ] [ 3 ]
[ ⬅️ Назад ]
```

**modern**

```html
<tg-emoji emoji-id="6037475557082403885">📄</tg-emoji> <b>Выбор страницы</b>

<b>Текущая:</b> <code>2 / 3</code>
```

```
[ 1 ] [ ✅ 2 ] [ 3 ]
[ Назад ⟨custom⟩ ]
```

## 5. Карточка объекта

An object card: go to it → show → change → dangerous → back.

**classic**

```html
👤 <b>Пользователь</b> <code>@user01</code> (<code>123456789</code>) → <code>#K7M2PX</code>

<b>Роль:</b> <code>Сотрудник</code>
<b>Статус:</b> 🟢 <code>в сети</code>

<b>Активность</b>
<b>Действий:</b> <code>345</code>
<b>Последнее:</b> <code>2 часа назад</code>

<blockquote>Карточка пользователя: роль, доступ и активность</blockquote>
```

```
[ 💬 Открыть чат ]
[ 👁 Подробнее ]
[ ✏️ Изменить роль ]
[ 🚫 Заблокировать ]
[ ⬅️ Назад ]
```

**modern**

```html
<tg-emoji emoji-id="6035084557378654059">👤</tg-emoji> <b>Пользователь</b> <code>@user01</code> (<code>123456789</code>) → <code>#K7M2PX</code>

┏ <b>Роль:</b> <code>Сотрудник</code>
┗ <b>Статус:</b> 🟢 <code>в сети</code>

<b>Активность</b>
┣ <b>Действий:</b> <code>345</code>
┗ <b>Последнее:</b> <code>2 часа назад</code>

<blockquote>Карточка пользователя: роль, доступ и активность</blockquote>
```

```
[ Открыть чат ⟨custom⟩ ]
[ Подробнее ⟨custom⟩ ]
[ Изменить роль ⟨custom⟩ ]
[ 🚫 Заблокировать ]
[ Назад ⟨custom⟩ ]
```

## 6. Ввод текста с отменой

A step that waits for typed data: the current value is visible, ✖️ Отмена drops the action.

**classic**

```html
✏️ <b>Изменить название</b>

<b>Сейчас:</b> <code>Главный канал</code>

<blockquote>Отправьте новое название одним сообщением, до 64 символов</blockquote>
```

```
[ ✖️ Отмена ]
```

**modern**

```html
<tg-emoji emoji-id="6039614175917903752">✏️</tg-emoji> <b>Изменить название</b>

<b>Сейчас:</b> <code>Главный канал</code>

<blockquote>Отправьте новое название одним сообщением, до 64 символов</blockquote>
```

```
[ Отмена ⟨custom⟩ ]
```

## 7. Загрузка файла с отменой

**classic**

```html
📎 <b>Загрузка файла</b>

<b>Файл:</b> <code>Не установлено</code>
<b>Не больше:</b> <code>20 МБ</code>

<blockquote>Отправьте файл одним сообщением</blockquote>
```

```
[ ✖️ Отмена ]
```

**modern**

```html
📎 <b>Загрузка файла</b>

┏ <b>Файл:</b> <code>Не установлено</code>
┗ <b>Не больше:</b> <code>20 МБ</code>

<blockquote>Отправьте файл одним сообщением</blockquote>
```

```
[ Отмена ⟨custom⟩ ]
```

## 8. Выбор нескольких

A choice: list → all / none → pages → search → continue, back.

**classic**

```html
👥 <b>Выбор пользователей</b>

<b>Выбрано:</b> <code>2 из 23</code>

<blockquote>Отметьте, кому отправить</blockquote>
```

```
[ @user01 • 393 ]
[ ✅ @user02 • 386 ]
[ @user03 • 379 ]
[ @user04 • 372 ]
[ ✅ @user05 • 365 ]
[ @user06 • 358 ]
[ @user07 • 351 ]
[ @user08 • 344 ]
[ @user09 • 337 ]
[ @user10 • 330 ]
[ ✅ Выбрать всех ]
[ ⬅️ ] [ 1 / 3 ] [ ➡️ ]
[ 🔎 Поиск ]
[ ➡️ Продолжить ]
[ ⬅️ Назад ]
```

**modern**

```html
<tg-emoji emoji-id="6032609071373226027">👥</tg-emoji> <b>Выбор пользователей</b>

<b>Выбрано:</b> <code>2 из 23</code>

<blockquote>Отметьте, кому отправить</blockquote>
```

```
[ @user01 • 393 ]
[ ✅ @user02 • 386 ]
[ @user03 • 379 ]
[ @user04 • 372 ]
[ ✅ @user05 • 365 ]
[ @user06 • 358 ]
[ @user07 • 351 ]
[ @user08 • 344 ]
[ @user09 • 337 ]
[ @user10 • 330 ]
[ Выбрать всех ⟨custom⟩ ]
[ ⬅️ ] [ 1 / 3 ] [ ➡️ ]
[ Поиск ⟨custom⟩ ]
[ Продолжить ⟨custom⟩ ]
[ Назад ⟨custom⟩ ]
```

## 9. Подтверждение опасного действия

A dangerous action asks once more. The safe answer is the second button.

**classic**

```html
⚠️ <b>Удалить канал?</b>

<b>Канал:</b> 🟢 <code>-1001234567890</code> • <code>Главный канал</code>

<blockquote>Канал пропадёт из списка, счётчики обнулятся</blockquote>
```

```
[ 🗑 Удалить ]
[ ✖️ Отмена ]
```

**modern**

```html
⚠️ <b>Удалить канал?</b>

<b>Канал:</b> 🟢 <code>-1001234567890</code> • <code>Главный канал</code>

<blockquote>Канал пропадёт из списка, счётчики обнулятся</blockquote>
```

```
[ Удалить ⟨custom⟩ ]
[ Отмена ⟨custom⟩ ]
```

## 10. Уведомление администратору

A notification to administrators: ❕ title, the subject, a quote with what the system already did.

**classic**

```html
❕ <b>Слишком частые нажатия:</b> <code>@user07</code> (<code>123456789</code>) → <code>#Q4RT8N</code>

<blockquote>Показано предупреждение. Действия выполнены</blockquote>
```

```
[ ✖️ Скрыть ]
```

**modern**

```html
<tg-emoji emoji-id="6030563507299160824">❕</tg-emoji> <b>Слишком частые нажатия:</b> <code>@user07</code> (<code>123456789</code>) → <code>#Q4RT8N</code>

<blockquote>Показано предупреждение. Действия выполнены</blockquote>
```

```
[ Скрыть ⟨custom⟩ ]
```

## 11. Канал связи

A communication channel (a bot, a group): state line, toggle, check, reinstall.

**classic**

```html
💬 <b>Канал уведомлений</b>
🟢 <code>@example_bot</code> • <code>1280</code>

<b>Уведомления:</b> <code>🔔 Включены</code>

<b>Бот:</b> 🟢 <code>@example_bot</code> • <code>Уведомления</code> • <code>1280</code>

<b>Утрачено:</b> 🗑 <code>0</code>

<blockquote>Куда бот отправляет уведомления. Проверьте канал после установки</blockquote>
```

```
[ 🤖 Перейти в бота ]
[ 🔕 Выключить ]
[ ♻️ Проверить ] [ 🔄 Переустановить ]
[ ⬅️ Назад ]
```

**modern**

```html
<tg-emoji emoji-id="6034831751308644168">💬</tg-emoji> <b>Канал уведомлений</b>
🟢 <code>@example_bot</code> • <code>1280</code>

<b>Уведомления:</b> <code>🔔 Включены</code>

<b>Бот:</b> 🟢 <code>@example_bot</code> • <code>Уведомления</code> • <code>1280</code>

<b>Утрачено:</b> <tg-emoji emoji-id="6039522349517115015">🗑</tg-emoji> <code>0</code>

<blockquote>Куда бот отправляет уведомления. Проверьте канал после установки</blockquote>
```

```
[ Перейти в бота ⟨custom⟩ ]
[ Выключить ⟨custom⟩ ]
[ ♻️ Проверить ] [ Переустановить ⟨custom⟩ ]
[ Назад ⟨custom⟩ ]
```

## 12. Секрет: показать → скопировать

A secret is never in the text: «👁 Показать» turns into «📋 Скопировать», Telegram copies it itself.
    Leaving the screen turns the button back.

**classic**

```html
🤖 <b>Бот</b>

<b>Токен:</b> <code>•••• 7xQa</code>

<blockquote>Токен виден только вам</blockquote>
```

```
[ 📋 Скопировать токен ]
[ ⬅️ Назад ]
```

**modern**

```html
<tg-emoji emoji-id="6030400221232501136">🤖</tg-emoji> <b>Бот</b>

<b>Токен:</b> <code>•••• 7xQa</code>

<blockquote>Токен виден только вам</blockquote>
```

```
[ Скопировать токен ⟨custom⟩ ]
[ Назад ⟨custom⟩ ]
```
