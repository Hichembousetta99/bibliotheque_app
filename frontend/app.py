import customtkinter as ctk
import requests
import threading
from tkinter import messagebox

BASE_URL = "http://localhost:5000/api"

CATEGORIES = ["Roman", "Science", "Histoire", "Informatique",
              "Philosophie", "Art", "Biographie", "Jeunesse", "Autre"]
STATUTS = ["disponible", "emprunté", "réservé"]
STATUT_COLORS = {"disponible": "#4caf50", "emprunté": "#ff9800", "réservé": "#2196f3"}
COL_NAMES  = ["ID", "Titre", "Auteur", "Catégorie", "Année", "Dispo", "Statut"]
COL_WIDTHS = [60,   280,     190,      130,          70,      60,      110]


# ─────────────────────────────────────────────────────────────────────────────
class BibliothequeApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Bibliothèque Intelligente")
        self.geometry("1340x820")
        self.minsize(1050, 650)

        self.selected_book: dict | None = None
        self.book_rows: list[tuple[dict, ctk.CTkFrame]] = []
        self.conversation_history: list = []

        self._build_ui()
        self.after(200, self.load_books)

    # ──────────────────────────── UI SETUP ───────────────────────────────────
    def _build_ui(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_header()
        self._build_tabs()

    def _build_header(self):
        hdr = ctk.CTkFrame(self, height=62, corner_radius=0, fg_color="#0d1b2a")
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_propagate(False)
        ctk.CTkLabel(hdr, text="  Bibliothèque Intelligente",
                     font=ctk.CTkFont(size=23, weight="bold"),
                     text_color="#4fc3f7").pack(side="left", padx=18, pady=12)

    def _build_tabs(self):
        self.tabs = ctk.CTkTabview(self, anchor="nw")
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=8, pady=(4, 8))
        self._tab_livres  = self.tabs.add("  Gestion des Livres  ")
        self._tab_chatbot = self.tabs.add("  Assistant IA  ")
        self._build_livres_tab()
        self._build_chatbot_tab()

    # ──────────────────────────── LIVRES TAB ─────────────────────────────────
    def _build_livres_tab(self):
        t = self._tab_livres
        t.grid_rowconfigure(1, weight=1)
        t.grid_columnconfigure(0, weight=1)

        # ── Search bar
        sf = ctk.CTkFrame(t)
        sf.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 2))

        ctk.CTkLabel(sf, text="Recherche :", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=(10, 4))
        self._search_var = ctk.StringVar()
        se = ctk.CTkEntry(sf, textvariable=self._search_var,
                          placeholder_text="Titre, auteur ou ID…", width=310, height=36)
        se.pack(side="left", padx=4)
        se.bind("<Return>", lambda _e: self.search_books())

        ctk.CTkButton(sf, text="Rechercher",  command=self.search_books,
                      width=110, height=36).pack(side="left", padx=3)
        ctk.CTkButton(sf, text="Tout afficher", command=self.load_books,
                      width=115, height=36, fg_color="#455a64",
                      hover_color="#37474f").pack(side="left", padx=3)

        self._stats_lbl = ctk.CTkLabel(sf, text="", text_color="#888", font=ctk.CTkFont(size=12))
        self._stats_lbl.pack(side="right", padx=14)

        # ── Table container
        tc = ctk.CTkFrame(t)
        tc.grid(row=1, column=0, sticky="nsew", padx=4, pady=2)
        tc.grid_rowconfigure(1, weight=1)
        tc.grid_columnconfigure(0, weight=1)

        # Header row
        hf = ctk.CTkFrame(tc, height=36, fg_color="#1a3a5c", corner_radius=0)
        hf.grid(row=0, column=0, sticky="ew")
        hf.grid_propagate(False)
        inner = ctk.CTkFrame(hf, fg_color="transparent")
        inner.pack(side="left", padx=6, fill="y")
        for name, w in zip(COL_NAMES, COL_WIDTHS):
            ctk.CTkLabel(inner, text=name, width=w,
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color="#90caf9").pack(side="left")

        # Scrollable rows
        self._rows_frame = ctk.CTkScrollableFrame(tc, fg_color="#111827")
        self._rows_frame.grid(row=1, column=0, sticky="nsew")

        # ── Action buttons
        bf = ctk.CTkFrame(t, height=54)
        bf.grid(row=2, column=0, sticky="ew", padx=4, pady=4)
        bf.grid_propagate(False)

        ctk.CTkButton(bf, text="+ Ajouter", command=self.open_add_dialog,
                      fg_color="#2e7d32", hover_color="#1b5e20",
                      width=145, height=38, font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=8, pady=8)
        ctk.CTkButton(bf, text="Modifier", command=self.open_edit_dialog,
                      fg_color="#e65100", hover_color="#bf360c",
                      width=130, height=38).pack(side="left", padx=4, pady=8)
        ctk.CTkButton(bf, text="Supprimer", command=self.delete_book,
                      fg_color="#b71c1c", hover_color="#8b0000",
                      width=130, height=38).pack(side="left", padx=4, pady=8)
        ctk.CTkButton(bf, text="Aperçu", command=self.open_preview_dialog,
                      fg_color="#6a1b9a", hover_color="#4a148c",
                      width=120, height=38).pack(side="left", padx=4, pady=8)

        self._sel_lbl = ctk.CTkLabel(bf, text="Aucun livre sélectionné",
                                     text_color="#607d8b",
                                     font=ctk.CTkFont(size=12, slant="italic"))
        self._sel_lbl.pack(side="right", padx=14)

    # ──────────────────────────── CHATBOT TAB ────────────────────────────────
    def _build_chatbot_tab(self):
        t = self._tab_chatbot
        t.grid_rowconfigure(0, weight=1)
        t.grid_columnconfigure(0, weight=1)

        outer = ctk.CTkFrame(t)
        outer.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        outer.grid_rowconfigure(0, weight=1)
        outer.grid_columnconfigure(0, weight=1)

        # Chat display
        self._chat_frame = ctk.CTkScrollableFrame(outer, fg_color="#0d1117")
        self._chat_frame.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        self._chat_frame.grid_columnconfigure(0, weight=1)

        # Input bar
        inp = ctk.CTkFrame(outer, height=58)
        inp.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 4))
        inp.grid_propagate(False)
        inp.grid_columnconfigure(0, weight=1)

        self._chat_entry = ctk.CTkEntry(
            inp,
            placeholder_text="Posez votre question… ex: 'Les Misérables est-il disponible ?'",
            height=40, font=ctk.CTkFont(size=13))
        self._chat_entry.grid(row=0, column=0, sticky="ew", padx=(10, 6), pady=9)
        self._chat_entry.bind("<Return>", lambda _e: self.send_message())

        self._send_btn = ctk.CTkButton(
            inp, text="Envoyer ▶", command=self.send_message,
            width=120, height=40, font=ctk.CTkFont(size=13, weight="bold"))
        self._send_btn.grid(row=0, column=1, padx=(0, 10), pady=9)

        # ── Boutons de questions rapides
        qf = ctk.CTkFrame(outer, fg_color="transparent")
        qf.grid(row=2, column=0, sticky="ew", padx=4, pady=(0, 6))

        ctk.CTkLabel(qf, text="Questions rapides :", text_color="#607d8b",
                     font=ctk.CTkFont(size=11)).pack(side="left", padx=8)
        quick = [
            ("Livres disponibles", "Quels livres sont actuellement disponibles ?"),
            ("Romans romantiques", "Propose-moi un roman romantique facile à lire"),
            ("Victor Hugo", "Quels livres de Victor Hugo avez-vous ?"),
            ("Livres d'informatique", "Quels livres d'informatique sont disponibles ?"),
        ]
        for label, question in quick:
            ctk.CTkButton(qf, text=label, width=150, height=28,
                          font=ctk.CTkFont(size=11),
                          fg_color="#1e3a5f", hover_color="#2a4e7a",
                          command=lambda q=question: self._quick_question(q)).pack(side="left", padx=3)

        # Welcome message
        self._add_bot_msg(
            "Bonjour ! Je suis votre assistant de bibliothèque.\n\n"
            "Je peux vous aider à :\n"
            "  • Vérifier si un livre est disponible (par titre ou ID)\n"
            "  • Rechercher des livres par auteur ou catégorie\n"
            "  • Faire des recommandations personnalisées\n\n"
            "Posez votre question ou utilisez les boutons ci-dessous !"
        )

    # ──────────────────────────── BOOKS DISPLAY ──────────────────────────────
    def load_books(self, books: list | None = None):
        if books is None:
            try:
                r = requests.get(f"{BASE_URL}/livres/", timeout=6)
                r.raise_for_status()
                books = r.json()
            except Exception as exc:
                messagebox.showerror("Erreur serveur",
                                     f"Impossible de contacter le backend Flask.\n\n{exc}\n\n"
                                     "Assurez-vous que backend/app.py est démarré.")
                return

        for w in self._rows_frame.winfo_children():
            w.destroy()
        self.book_rows.clear()
        self.selected_book = None
        self._sel_lbl.configure(text="Aucun livre sélectionné", text_color="#607d8b")
        self._stats_lbl.configure(text=f"{len(books)} livre(s)")

        for i, book in enumerate(books):
            bg = "#1e2637" if i % 2 == 0 else "#161e2e"
            row = ctk.CTkFrame(self._rows_frame, fg_color=bg, height=35, corner_radius=3)
            row.pack(fill="x", padx=2, pady=1)
            row.pack_propagate(False)

            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(side="left", padx=4, fill="y")

            titre  = book.get("titre", "")
            auteur = book.get("auteur", "")
            statut = book.get("statut", "")
            values = [
                str(book.get("id_livre", "")),
                titre[:36]  + "…" if len(titre)  > 36 else titre,
                auteur[:24] + "…" if len(auteur) > 24 else auteur,
                book.get("categorie", ""),
                str(book.get("annee_publication", "") or ""),
                str(book.get("quantite_disponible", "")),
                statut,
            ]

            for j, (val, w) in enumerate(zip(values, COL_WIDTHS)):
                kw = {}
                if j == 6:
                    kw = {"text_color": STATUT_COLORS.get(val, "white"),
                          "font": ctk.CTkFont(size=12, weight="bold")}
                else:
                    kw = {"font": ctk.CTkFont(size=12)}
                ctk.CTkLabel(inner, text=val, width=w, anchor="w", **kw).pack(side="left")

            book_copy = dict(book)
            for widget in [row, inner] + inner.winfo_children():
                widget.bind("<Button-1>", lambda _e, b=book_copy, r=row: self._select_book(b, r))

            self.book_rows.append((book_copy, row))

    def _select_book(self, book: dict, row_widget: ctk.CTkFrame):
        for i, (_b, r) in enumerate(self.book_rows):
            r.configure(fg_color="#1e2637" if i % 2 == 0 else "#161e2e")
        self.selected_book = book
        row_widget.configure(fg_color="#1e3d6e")
        self._sel_lbl.configure(
            text=f"Sélectionné : [ID {book['id_livre']}]  {book['titre']}",
            text_color="#90caf9")

    def search_books(self):
        q = self._search_var.get().strip()
        if not q:
            self.load_books()
            return
        try:
            r = requests.get(f"{BASE_URL}/livres/search", params={"q": q}, timeout=6)
            self.load_books(r.json())
        except Exception as exc:
            messagebox.showerror("Erreur", str(exc))

    # ──────────────────────────── CRUD DIALOGS ───────────────────────────────
    def open_add_dialog(self):
        BookDialog(self, title="Ajouter un livre", on_save=self._save_new_book)

    def open_edit_dialog(self):
        if not self.selected_book:
            messagebox.showwarning("Sélection requise", "Cliquez d'abord sur un livre dans la liste.")
            return
        BookDialog(self, title="Modifier le livre",
                   book_data=self.selected_book, on_save=self._update_book)

    def _save_new_book(self, data: dict):
        try:
            r = requests.post(f"{BASE_URL}/livres/", json=data, timeout=6)
            if r.status_code == 201:
                messagebox.showinfo("Succès", "Livre ajouté avec succès !")
                self.load_books()
            else:
                messagebox.showerror("Erreur", r.json().get("error", "Erreur inconnue"))
        except Exception as exc:
            messagebox.showerror("Erreur", str(exc))

    def _update_book(self, data: dict):
        try:
            bid = self.selected_book["id_livre"]
            r = requests.put(f"{BASE_URL}/livres/{bid}", json=data, timeout=6)
            if r.status_code == 200:
                messagebox.showinfo("Succès", "Livre modifié avec succès !")
                self.load_books()
            else:
                messagebox.showerror("Erreur", r.json().get("error", "Erreur inconnue"))
        except Exception as exc:
            messagebox.showerror("Erreur", str(exc))

    def delete_book(self):
        if not self.selected_book:
            messagebox.showwarning("Sélection requise", "Cliquez d'abord sur un livre dans la liste.")
            return
        b = self.selected_book
        if messagebox.askyesno("Confirmation",
                                f"Supprimer définitivement :\n\n«  {b['titre']}  »\n de {b['auteur']} ?"):
            try:
                r = requests.delete(f"{BASE_URL}/livres/{b['id_livre']}", timeout=6)
                if r.status_code == 200:
                    messagebox.showinfo("Succès", "Livre supprimé.")
                    self.load_books()
                else:
                    messagebox.showerror("Erreur", r.json().get("error", "Erreur inconnue"))
            except Exception as exc:
                messagebox.showerror("Erreur", str(exc))

    def open_preview_dialog(self):
        if not self.selected_book:
            messagebox.showwarning("Sélection requise", "Cliquez d'abord sur un livre dans la liste.")
            return
        BookPreviewDialog(self, self.selected_book)

    # ──────────────────────────── CHATBOT ────────────────────────────────────
    def _add_user_msg(self, text: str):
        self._add_message(text, is_user=True)

    def _add_bot_msg(self, text: str):
        self._add_message(text, is_user=False)

    def _add_message(self, text: str, is_user: bool):
        bubble = ctk.CTkFrame(
            self._chat_frame,
            fg_color="#1a3a5c" if is_user else "#1a2e1a",
            corner_radius=12)
        bubble.grid(sticky="e" if is_user else "w",
                    padx=(80 if is_user else 6, 6 if is_user else 80),
                    pady=4)
        bubble.grid_columnconfigure(0, weight=1)

        who = "Vous" if is_user else "Assistant IA"
        ctk.CTkLabel(bubble, text=who,
                     font=ctk.CTkFont(size=11, weight="bold"),
                     text_color="#4fc3f7" if is_user else "#81c784",
                     anchor="w").grid(row=0, column=0, sticky="w", padx=12, pady=(8, 2))

        ctk.CTkLabel(bubble, text=text, wraplength=700,
                     justify="left", font=ctk.CTkFont(size=13),
                     anchor="w").grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 10))

        self.after(60, lambda: self._chat_frame._parent_canvas.yview_moveto(1.0))

    def _quick_question(self, question: str):
        self._chat_entry.delete(0, "end")
        self._chat_entry.insert(0, question)
        self.send_message()

    def send_message(self):
        msg = self._chat_entry.get().strip()
        if not msg:
            return
        self._chat_entry.delete(0, "end")
        self._add_user_msg(msg)
        self._send_btn.configure(state="disabled", text="…")

        def _fetch():
            try:
                r = requests.post(
                    f"{BASE_URL}/chatbot/message",
                    json={"message": msg, "history": self.conversation_history},
                    timeout=40)
                data = r.json()
                reply   = data.get("response", "Désolé, une erreur est survenue.")
                self.conversation_history = data.get("history", self.conversation_history)
            except requests.exceptions.ConnectionError:
                reply = "Erreur : impossible de joindre le serveur. Vérifiez que backend/app.py est bien démarré."
            except Exception as exc:
                reply = f"Erreur : {exc}"
            self.after(0, lambda: self._on_reply(reply))

        threading.Thread(target=_fetch, daemon=True).start()

    def _on_reply(self, text: str):
        self._add_bot_msg(text)
        self._send_btn.configure(state="normal", text="Envoyer ▶")


# ─────────────────────────────────────────────────────────────────────────────
class BookDialog(ctk.CTkToplevel):
    def __init__(self, parent, title: str, on_save, book_data: dict | None = None):
        super().__init__(parent)
        self.title(title)
        self.geometry("500x560")
        self.resizable(False, False)
        self.grab_set()
        self.lift()
        self.focus_force()

        self.on_save   = on_save
        self.book_data = book_data
        self._build_form()
        if book_data:
            self._fill(book_data)

    def _build_form(self):
        ctk.CTkLabel(self, text=self.title(),
                     font=ctk.CTkFont(size=18, weight="bold")).pack(pady=14)

        frm = ctk.CTkFrame(self)
        frm.pack(fill="both", expand=True, padx=22, pady=(0, 8))

        self.entries: dict[str, ctk.CTkEntry] = {}

        text_fields = [
            ("Titre  *",             "titre"),
            ("Auteur  *",            "auteur"),
            ("Année de publication", "annee"),
            ("Quantité disponible",  "quantite"),
        ]
        for label, key in text_fields:
            ctk.CTkLabel(frm, text=label, anchor="w").pack(fill="x", padx=8, pady=(10, 2))
            e = ctk.CTkEntry(frm, height=36)
            e.pack(fill="x", padx=8)
            self.entries[key] = e

        ctk.CTkLabel(frm, text="Catégorie", anchor="w").pack(fill="x", padx=8, pady=(10, 2))
        self._cat_var = ctk.StringVar(value="Roman")
        ctk.CTkOptionMenu(frm, variable=self._cat_var, values=CATEGORIES, height=36).pack(fill="x", padx=8)

        ctk.CTkLabel(frm, text="Statut", anchor="w").pack(fill="x", padx=8, pady=(10, 2))
        self._stat_var = ctk.StringVar(value="disponible")
        ctk.CTkOptionMenu(frm, variable=self._stat_var, values=STATUTS, height=36).pack(fill="x", padx=8)

        # Buttons
        bf = ctk.CTkFrame(self, fg_color="transparent")
        bf.pack(fill="x", padx=22, pady=14)
        ctk.CTkButton(bf, text="Annuler", command=self.destroy,
                      fg_color="#455a64", hover_color="#37474f", width=140).pack(side="left")
        ctk.CTkButton(bf, text="Enregistrer", command=self._submit,
                      fg_color="#2e7d32", hover_color="#1b5e20", width=140).pack(side="right")

    def _fill(self, d: dict):
        self.entries["titre"].insert(0,    d.get("titre", ""))
        self.entries["auteur"].insert(0,   d.get("auteur", ""))
        self.entries["annee"].insert(0,    str(d.get("annee_publication", "") or ""))
        self.entries["quantite"].insert(0, str(d.get("quantite_disponible", 1)))
        if d.get("categorie") in CATEGORIES:
            self._cat_var.set(d["categorie"])
        if d.get("statut") in STATUTS:
            self._stat_var.set(d["statut"])

    def _submit(self):
        titre  = self.entries["titre"].get().strip()
        auteur = self.entries["auteur"].get().strip()
        if not titre or not auteur:
            messagebox.showwarning("Champs requis", "Titre et Auteur sont obligatoires.", parent=self)
            return
        try:
            annee    = int(self.entries["annee"].get())    if self.entries["annee"].get().strip()    else None
            quantite = int(self.entries["quantite"].get()) if self.entries["quantite"].get().strip() else 1
        except ValueError:
            messagebox.showwarning("Erreur de saisie",
                                   "Année et Quantité doivent être des nombres entiers.", parent=self)
            return

        self.on_save({
            "titre": titre,
            "auteur": auteur,
            "categorie": self._cat_var.get(),
            "annee_publication": annee,
            "quantite_disponible": quantite,
            "statut": self._stat_var.get(),
        })
        self.destroy()


# ─────────────────────────────────────────────────────────────────────────────
class BookPreviewDialog(ctk.CTkToplevel):
    def __init__(self, parent, book: dict):
        super().__init__(parent)
        self.title("Aperçu du livre")
        self.geometry("480x420")
        self.resizable(False, False)
        self.grab_set()
        self.lift()
        self.focus_force()
        self._build(book)

    def _build(self, b: dict):
        ctk.CTkLabel(self, text="Détails du livre",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color="#4fc3f7").pack(pady=(18, 10))

        card = ctk.CTkFrame(self, fg_color="#1a2535", corner_radius=12)
        card.pack(fill="both", expand=True, padx=24, pady=(0, 14))

        statut = b.get("statut", "")
        fields = [
            ("ID",                str(b.get("id_livre", ""))),
            ("Titre",             b.get("titre", "")),
            ("Auteur",            b.get("auteur", "")),
            ("Catégorie",         b.get("categorie", "")),
            ("Année de publication", str(b.get("annee_publication", "") or "—")),
            ("Quantité disponible",  str(b.get("quantite_disponible", ""))),
            ("Statut",            statut),
        ]

        for label, value in fields:
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=5)
            ctk.CTkLabel(row, text=f"{label} :", width=170, anchor="w",
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color="#90caf9").pack(side="left")
            color = STATUT_COLORS.get(value, "white") if label == "Statut" else "white"
            ctk.CTkLabel(row, text=value, anchor="w",
                         font=ctk.CTkFont(size=13),
                         text_color=color).pack(side="left", fill="x", expand=True)

        ctk.CTkButton(self, text="Fermer", command=self.destroy,
                      fg_color="#455a64", hover_color="#37474f",
                      width=140, height=36).pack(pady=(0, 18))


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = BibliothequeApp()
    app.mainloop()
