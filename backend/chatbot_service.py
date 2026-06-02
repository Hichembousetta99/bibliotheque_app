import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def _format_books(books):
    if not books:
        return "La bibliothèque est actuellement vide."
    lines = ["INVENTAIRE COMPLET DE LA BIBLIOTHEQUE :"]
    lines.append("=" * 80)
    for b in books:
        lines.append(
            f"ID={b['id_livre']} | "
            f"Titre: \"{b['titre']}\" | "
            f"Auteur: {b['auteur']} | "
            f"Catégorie: {b['categorie']} | "
            f"Année: {b.get('annee_publication') or 'N/A'} | "
            f"Exemplaires: {b['quantite_disponible']} | "
            f"Statut: {b['statut']}"
        )
    lines.append("=" * 80)
    return "\n".join(lines)


def chat_with_claude(user_message: str, books: list, history: list | None = None) -> tuple[str, list]:
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    books_context = _format_books(books)

    system_prompt = f"""Tu es un assistant IA intelligent pour une bibliothèque.
Tu as accès à l'inventaire complet et tu réponds aux questions en te basant UNIQUEMENT sur les données réelles ci-dessous.

{books_context}

Règles :
- Réponds toujours en français, de façon claire et concise
- Pour une question sur un ID précis, cherche l'ID exact dans la liste
- Un livre est "disponible" si son statut est "disponible" ET sa quantité > 0
- Pour des recommandations, propose uniquement des livres disponibles
- Si un livre demandé n'existe pas dans la liste, dis-le honnêtement
- Tu peux suggérer des alternatives si le livre demandé n'est pas trouvé
- Indique toujours l'ID du livre dans tes réponses pour faciliter la recherche
"""

    messages = [{"role": "system", "content": system_prompt}]
    for msg in (history or []):
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        max_tokens=1024,
    )

    assistant_text = response.choices[0].message.content

    updated_history = list(history) if history else []
    updated_history.append({"role": "user", "content": user_message})
    updated_history.append({"role": "assistant", "content": assistant_text})

    return assistant_text, updated_history
