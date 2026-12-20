import os
import threading
import traceback
from flask import Flask

app = Flask(__name__)

@app.route("/")
@app.route("/health")
def health():
    return "OK", 200

def run_bot():
    try:
        print("BOT: starting...", flush=True)
        from bot import main as bot_main
        bot_main()
        print("BOT: finished (unexpected)", flush=True)
    except Exception as e:
        print("BOT ERROR:", repr(e), flush=True)
        traceback.print_exc()

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
