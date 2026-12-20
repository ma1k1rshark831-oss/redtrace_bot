import os
import socket

_orig_getaddrinfo = socket.getaddrinfo
def _getaddrinfo_ipv4(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _getaddrinfo_ipv4

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.request import HTTPXRequest

from lookup import lookup_any

TOKEN = os.getenv("BOT_TOKEN", "")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "REDTRACE OSINT\n"
        "Команда: /lookup <номер или @username>\n"
        "Примеры:\n"
        "  /lookup +14155552671\n"
        "  /lookup @durov\n"
        "  /lookup durov"
    )

async def lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Использование: /lookup <номер или @username>")
        return

    query = context.args[0].strip()
    await update.message.reply_text(f"Поиск: {query}...")

    try:
        result = lookup_any(query)
    except Exception as e:
        result = f"Ошибка поиска: {e}"

    if len(result) > 4096:
        for i in range(0, len(result), 4000):
            await update.message.reply_text(result[i:i+4000])
    else:
        await update.message.reply_text(result)

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не установлен")

    get_updates_request = HTTPXRequest(
        connection_pool_size=1,
        read_timeout=30.0,
        connect_timeout=10.0,
    )
    regular_request = HTTPXRequest(
        connection_pool_size=8,
        read_timeout=10.0,
        connect_timeout=10.0,
    )
    app = (
        Application.builder()
        .token(TOKEN)
        .get_updates_request(get_updates_request)
        .request(regular_request)
        .build()
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("lookup", lookup))
    app.run_polling()

if __name__ == "__main__":
    main()
