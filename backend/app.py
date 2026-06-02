import os
import sys
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.dirname(__file__))

from routes.livres import livres_bp
from routes.chatbot import chatbot_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(livres_bp, url_prefix="/api/livres")
app.register_blueprint(chatbot_bp, url_prefix="/api/chatbot")


@app.route("/")
def index():
    return {"status": "ok", "message": "Bibliothèque Intelligente API"}


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    print(f"Serveur Flask démarré sur http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
