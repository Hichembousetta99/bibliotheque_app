from flask import Blueprint, request, jsonify
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from database import get_all_books
from chatbot_service import chat_with_claude

chatbot_bp = Blueprint("chatbot", __name__)


@chatbot_bp.route("/message", methods=["POST"])
def message():
    try:
        data = request.get_json()
        if not data or not data.get("message"):
            return jsonify({"error": "Message manquant"}), 400

        user_message = data["message"].strip()
        history = data.get("history", [])

        books = get_all_books()
        response_text, updated_history = chat_with_claude(user_message, books, history)

        return jsonify({
            "response": response_text,
            "history": updated_history,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
