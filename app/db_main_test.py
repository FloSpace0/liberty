import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "liberty.db"


def get_connection():
    """Apre la connessione al DB con impostazioni sicure per la SD del Pi Zero W."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = (
        sqlite3.Row
    )  # Permette di leggere i dati per nome colonna (es. row["nome"])
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn


def init_db():
    """Crea la tabella se non esiste ancora."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS personaggi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                eta INTEGER NOT NULL,
                data_nascita TEXT,           -- Formato consigliato: 'YYYY-MM-DD'
                stat_str INTEGER DEFAULT 10, -- Forza
                stat_int INTEGER DEFAULT 10, -- Intelligenza
                stat_dex INTEGER DEFAULT 10, -- Destrezza
                stat_vit INTEGER DEFAULT 10, -- Vitalità / Resistenza
                stat_cha INTEGER DEFAULT 10, -- Carisma
                aggiornato_il TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def salva_personaggio(
    nome, eta, data_nascita, str_val=10, int_val=10, dex_val=10, vit_val=10, cha_val=10
):
    """Inserisce un nuovo personaggio o aggiorna quello esistente con lo stesso nome."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO personaggi (nome, eta, data_nascita, stat_str, stat_int, stat_dex, stat_vit, stat_cha)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(nome) DO UPDATE SET
                eta = excluded.eta,
                data_nascita = excluded.data_nascita,
                stat_str = excluded.stat_str,
                stat_int = excluded.stat_int,
                stat_dex = excluded.stat_dex,
                stat_vit = excluded.stat_vit,
                stat_cha = excluded.stat_cha,
                aggiornato_il = CURRENT_TIMESTAMP
        """,
            (nome, eta, data_nascita, str_val, int_val, dex_val, vit_val, cha_val),
        )


def carica_personaggio(nome):
    """Restituisce un dizionario con i dati del personaggio, oppure None se non esiste."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM personaggi WHERE nome = ?", (nome,)
        ).fetchone()
        return dict(row) if row else None


def modifica_stat(nome, stat_nome, delta):
    """Aumenta o diminuisce una statistica specifica (es. +1 a 'stat_int')."""
    colonne_valide = {"stat_str", "stat_int", "stat_dex", "stat_vit", "stat_cha"}
    if stat_nome not in colonne_valide:
        raise ValueError(f"Statistica non valida: {stat_nome}")

    with get_connection() as conn:
        conn.execute(
            f"""
            UPDATE personaggi
            SET {stat_nome} = {stat_nome} + ?,
                aggiornato_il = CURRENT_TIMESTAMP
            WHERE nome = ?
        """,
            (delta, nome),
        )


# --- TEST RAPIDO (eseguendo direttamente `python3 db.py`) ---
if __name__ == "__main__":
    init_db()

    # Creazione / salvataggio di un personaggio di esempio
    salva_personaggio(
        nome="Alex",
        eta=22,
        data_nascita="2004-05-14",
        str_val=12,
        int_val=16,
        dex_val=14,
        vit_val=11,
        cha_val=13,
    )

    # Aggiunge +1 all'Intelligenza
    modifica_stat("Alex", "stat_int", +1)

    # Lettura dei dati dal DB
    pg = carica_personaggio("Alex")
    if pg:
        print(
            f"Personaggio: {pg['nome']} ({pg['eta']} anni, nato il {pg['data_nascita']})"
        )
        print(
            f"STR: {pg['stat_str']} | INT: {pg['stat_int']} | DEX: {pg['stat_dex']} | VIT: {pg['stat_vit']} | CHA: {pg['stat_cha']}"
        )
