from db import db_connection
from psycopg2 import Error

GLOBAL_SESSION = "global"  


def save_message(role: str, content: str, graph_data: str = None):
    """
    Saves a single message to chat_history.
    role       : 'user' or 'bot'
    content    : message text
    graph_data : base64 chart string or None
    """
    conn = db_connection()
    if conn is None:
        print("❌ Could not save message — no DB connection")
        return

    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO chat_history (role, content, session_id, graph_data)
            VALUES (%s, %s, %s, %s)
        """, (role, content, GLOBAL_SESSION, graph_data))
        conn.commit()
    except Error as e:
        print(f"❌ Failed to save message: {e}")
    finally:
        conn.close()


def get_recent_messages(limit: int = 5) -> list:
    """
    Returns the last N messages from chat_history.
    Used to build Groq context for follow-up questions.

    Returns list of dicts:
    [
        {"role": "user", "content": "What flowers do we have?"},
        {"role": "bot",  "content": "We have roses, tulips..."},
        ...
    ]
    """
    conn = db_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT role, content
            FROM chat_history
            WHERE session_id = %s
            ORDER BY created_at DESC
            LIMIT %s
        """, (GLOBAL_SESSION, limit))
        rows = cursor.fetchall()
        rows.reverse()
        return [{"role": row[0], "content": row[1]} for row in rows]
    except Error as e:
        print(f"❌ Failed to fetch messages: {e}")
        return []
    finally:
        conn.close()


def get_all_messages() -> list:
    """
    Returns full chat history.
    Used by frontend to load history on page refresh.
    """
    conn = db_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT role, content, graph_data, created_at
            FROM chat_history
            WHERE session_id = %s
            ORDER BY created_at ASC
        """, (GLOBAL_SESSION,))
        rows = cursor.fetchall()
        return [
            {
                "role":       row[0],
                "content":    row[1],
                "graph_data": row[2],
                "created_at": str(row[3])
            }
            for row in rows
        ]
    except Error as e:
        print(f"❌ Failed to fetch history: {e}")
        return []
    finally:
        conn.close()


def clear_history():
    """
    Deletes all messages from chat_history.
    Called when user hits the Clear button.
    """
    conn = db_connection()
    if conn is None:
        print("❌ Could not clear history — no DB connection")
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM chat_history
            WHERE session_id = %s
        """, (GLOBAL_SESSION,))
        conn.commit()
        print("✅ Chat history cleared")
        return True
    except Error as e:
        print(f"❌ Failed to clear history: {e}")
        return False
    finally:
        conn.close()
