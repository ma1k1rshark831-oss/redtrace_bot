import os
import threading
from flask import Flask
from bot import main as bot_main

app = Flask(__name__)

@app.route("/")
@app.route("/health")
def health():
    return "OK", 200

def run_bot():
    bot_main()

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
