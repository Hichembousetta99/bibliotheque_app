# Bibliothèque Intelligente

Application desktop de gestion de bibliothèque avec chatbot IA Claude.

## Stack technique
- **Backend** : Flask (API REST)
- **Frontend** : CustomTkinter (interface desktop)
- **Base de données** : MySQL
- **Chatbot** : API Anthropic Claude (claude-sonnet-4-6)

---

## Installation

### 1. Prérequis
- Python 3.10+
- MySQL Server démarré
- Compte Anthropic avec une clé API

### 2. Cloner / récupérer le projet
```
bibliotheque_app/
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── chatbot_service.py
│   └── routes/
│       ├── livres.py
│       └── chatbot.py
├── frontend/
│   └── app.py
├── sql/
│   └── setup.sql
├── .env.example
├── requirements.txt
└── README.md
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 4. Configurer l'environnement
Copiez `.env.example` en `.env` et remplissez vos valeurs :
```bash
copy .env.example .env
```
Éditez `.env` :
```env
ANTHROPIC_API_KEY=sk-ant-VOTRE_CLE_ICI
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=votre_mot_de_passe
DB_NAME=bibliotheque
```

### 5. Créer la base de données
Connectez-vous à MySQL et exécutez le script :
```bash
mysql -u root -p < sql/setup.sql
```
Ou ouvrez MySQL Workbench et exécutez le contenu de `sql/setup.sql`.

---

## Lancement

### Terminal 1 — Démarrer le backend Flask
```bash
cd bibliotheque_app/backend
python app.py
```
Le serveur démarre sur `http://localhost:5000`

### Terminal 2 — Démarrer l'interface graphique
```bash
cd bibliotheque_app/frontend
python app.py
```

---

## Fonctionnalités

### Gestion des livres (CRUD)
| Action | Description |
|--------|-------------|
| Ajouter | Formulaire complet avec catégorie et statut |
| Afficher | Tableau scrollable avec couleurs par statut |
| Modifier | Pré-remplissage automatique du formulaire |
| Supprimer | Confirmation avant suppression |
| Rechercher | Par titre, auteur ou ID |

### Chatbot IA
Le chatbot consulte la base de données en temps réel et répond en langage naturel.

Exemples de questions :
- *"Est-ce que le livre avec l'ID 5 existe ?"*
- *"Les Misérables est-il disponible ?"*
- *"Je cherche un roman romantique à recommander"*
- *"Quels livres de Victor Hugo avez-vous ?"*
- *"Combien d'exemplaires de Python Crash Course restent-il ?"*

---

## API REST (endpoints)

| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/api/livres/` | Tous les livres |
| GET | `/api/livres/<id>` | Un livre par ID |
| GET | `/api/livres/search?q=...` | Recherche |
| POST | `/api/livres/` | Ajouter un livre |
| PUT | `/api/livres/<id>` | Modifier un livre |
| DELETE | `/api/livres/<id>` | Supprimer un livre |
| POST | `/api/chatbot/message` | Envoyer un message au chatbot |
