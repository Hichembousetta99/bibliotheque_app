from flask import Blueprint, request, jsonify
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from database import get_all_books, get_book_by_id, add_book, update_book, delete_book, search_books

livres_bp = Blueprint("livres", __name__)


@livres_bp.route("/", methods=["GET"])
def get_livres():
    try:
        books = get_all_books()
        return jsonify(books)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@livres_bp.route("/<int:book_id>", methods=["GET"])
def get_livre(book_id):
    try:
        book = get_book_by_id(book_id)
        if book:
            return jsonify(book)
        return jsonify({"error": "Livre non trouvé"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@livres_bp.route("/search", methods=["GET"])
def search():
    try:
        query = request.args.get("q", "").strip()
        if not query:
            return jsonify(get_all_books())
        books = search_books(query)
        return jsonify(books)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@livres_bp.route("/", methods=["POST"])
def create_livre():
    try:
        data = request.get_json()
        if not data or not data.get("titre") or not data.get("auteur"):
            return jsonify({"error": "Titre et auteur sont obligatoires"}), 400
        book_id = add_book(data)
        return jsonify({"id_livre": book_id, "message": "Livre ajouté avec succès"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@livres_bp.route("/<int:book_id>", methods=["PUT"])
def update_livre(book_id):
    try:
        data = request.get_json()
        if not data or not data.get("titre") or not data.get("auteur"):
            return jsonify({"error": "Titre et auteur sont obligatoires"}), 400
        success = update_book(book_id, data)
        if success:
            return jsonify({"message": "Livre mis à jour"})
        return jsonify({"error": "Livre non trouvé"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@livres_bp.route("/<int:book_id>", methods=["DELETE"])
def delete_livre(book_id):
    try:
        success = delete_book(book_id)
        if success:
            return jsonify({"message": "Livre supprimé"})
        return jsonify({"error": "Livre non trouvé"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500
