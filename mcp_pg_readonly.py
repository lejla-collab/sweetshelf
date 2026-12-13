import os
import psycopg
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer

load_dotenv()
mcp = MCPServer("SweetShelf-Postgres-ReadOnly")


def get_conn():
    url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/sweetshelf")
    url = url.replace("postgresql+psycopg://", "postgresql://")
    return psycopg.connect(url)


@mcp.tool()
def get_dessert_by_id(dessert_id: int) -> dict:
    """Прочитать запись десерта из учебной БД PostgreSQL по ID (только чтение)."""
    with get_conn() as conn:
        conn.read_only = True
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, title, category, prep_minutes, difficulty, status, notes FROM desserts WHERE id = %s;",
                (dessert_id,),
            )
            row = cur.fetchone()
            if not row:
                return {"error": f"Запись с id={dessert_id} не найдена"}
            return {
                "id": row[0],
                "title": row[1],
                "category": row[2],
                "prep_minutes": row[3],
                "difficulty": row[4],
                "status": row[5],
                "notes": row[6],
            }


if __name__ == "__main__":
    mcp.run()