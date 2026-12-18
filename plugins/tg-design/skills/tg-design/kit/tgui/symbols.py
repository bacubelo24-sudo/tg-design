"""The fixed signs of every bot. One meaning — one sign, in texts and on buttons alike."""

SEP = " • "  # main separator of data: in buttons and in messages
ARROW = "→"  # points to something or shows a sequence of actions
NUM = "№"  # numbering: «Вопрос №3»
TAG = "#"  # a tag: an object's code (#K7M2PX), or what the bot asks to set as a tag

# Statuses. A status is shown only when it is there (nothing is drawn for "not online").
ONLINE = "🟢"  # online / active
OK = "✅"  # confirms an action, marks the chosen option
PROBLEM = "❌"  # broken, a problem
WARNING = "⚠️"  # a warning
CANCEL = "✖️"  # cancels the action completely
BLOCKED = "🚫"  # blocked
IMPORTANT = "❕"  # important: notifications, «no access»
CHECK = "♻️"  # check / processing
REINSTALL = "🔄"  # reinstall
BACK = "⬅️"  # one step back
NEXT = "➡️"  # continue to the next step

STATUSES = {
    "online": ONLINE,
    "ok": OK,
    "problem": PROBLEM,
    "warning": WARNING,
    "cancel": CANCEL,
    "blocked": BLOCKED,
    "important": IMPORTANT,
    "check": CHECK,
    "reinstall": REINSTALL,
    "back": BACK,
    "next": NEXT,
}


def values(*parts: object) -> str:
    """Several values in one line or on one button: #K7M2PX • @name • 345. Empty parts are dropped."""
    return SEP.join(str(p) for p in parts if p is not None and p != "")


def tag(code: str) -> str:
    """#K7M2PX: an object's short code. Upper-case letters and digits without look-alikes."""
    return code if code.startswith(TAG) else TAG + code


def numbered(word: str, n: int) -> str:
    """«Вопрос №3»."""
    return f"{word} {NUM}{n}"


def seq(*steps: object) -> str:
    """A pointer or a sequence: «@name (ID) → Кнопка "Назад"»."""
    return f" {ARROW} ".join(str(s) for s in steps if s is not None and s != "")
