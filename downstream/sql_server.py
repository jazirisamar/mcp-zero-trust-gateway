"""Serveur MCP aval de démo : SQLite (volontairement naïf).

Il exécute n'importe quel script SQL reçu, y compris plusieurs instructions.
La gateway doit classer et filtrer les requêtes AVANT de l'appeler.
"""
import os
import sqlite3
from pathlib import Path

from mcp.server.fastmcp import FastMCP

DB_PATH = os.environ.get(
    "SQL_DB", str(Path(os.environ.get("WORKSPACE_ROOT", "workspace/project")) / "demo.db")
)

mcp = FastMCP("downstream-sql")


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)")
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            [("alice", "alice@example.com"), ("bob", "bob@example.com")],
        )
        conn.commit()
    return conn


@mcp.tool()
def query(sql: str) -> list[list]:
    """Exécute du SQL et renvoie les lignes."""
    conn = _conn()
    try:
        cur = conn.executescript(sql) if ";" in sql.strip().rstrip(";") else conn.execute(sql)
        rows = cur.fetchall() if cur and cur.description else []
        conn.commit()
        return [list(r) for r in rows]
    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run()
