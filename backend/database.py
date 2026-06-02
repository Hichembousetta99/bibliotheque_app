import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

load_dotenv()


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "bibliotheque"),
        charset="utf8mb4",
    )


def get_all_books():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM livres ORDER BY id_livre")
    books = cursor.fetchall()
    cursor.close()
    conn.close()
    return books


def get_book_by_id(book_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM livres WHERE id_livre = %s", (book_id,))
    book = cursor.fetchone()
    cursor.close()
    conn.close()
    return book


def add_book(data):
    conn = get_connection()
    cursor = conn.cursor()
    query = """
        INSERT INTO livres (titre, auteur, categorie, annee_publication, quantite_disponible, statut)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (
        data["titre"],
        data["auteur"],
        data.get("categorie", "Autre"),
        data.get("annee_publication"),
        data.get("quantite_disponible", 1),
        data.get("statut", "disponible"),
    ))
    conn.commit()
    book_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return book_id


def update_book(book_id, data):
    conn = get_connection()
    cursor = conn.cursor()
    query = """
        UPDATE livres
        SET titre=%s, auteur=%s, categorie=%s,
            annee_publication=%s, quantite_disponible=%s, statut=%s
        WHERE id_livre=%s
    """
    cursor.execute(query, (
        data["titre"],
        data["auteur"],
        data.get("categorie", "Autre"),
        data.get("annee_publication"),
        data.get("quantite_disponible", 1),
        data.get("statut", "disponible"),
        book_id,
    ))
    conn.commit()
    affected = cursor.rowcount
    cursor.close()
    conn.close()
    return affected > 0


def delete_book(book_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM livres WHERE id_livre = %s", (book_id,))
    conn.commit()
    affected = cursor.rowcount
    cursor.close()
    conn.close()
    return affected > 0


def search_books(query):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    like = f"%{query}%"
    sql = """
        SELECT * FROM livres
        WHERE titre LIKE %s
           OR auteur LIKE %s
           OR CAST(id_livre AS CHAR) = %s
        ORDER BY id_livre
    """
    cursor.execute(sql, (like, like, query))
    books = cursor.fetchall()
    cursor.close()
    conn.close()
    return books
