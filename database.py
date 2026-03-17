import sqlite3

DB_NAME = "inventario.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # devuelve filas como diccionarios
    return conn

def crear_tabla():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT    NOT NULL,
            precio      REAL    NOT NULL,
            stock       INTEGER NOT NULL,
            descripcion TEXT
        )
    """)
    conn.commit()
    conn.close()