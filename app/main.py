from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.db import get_conn, create_schema

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

create_schema()

def get_user(x_api_key: str = Header(None)):
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="API-key saknas")

    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM todo_users WHERE api_key = %s",
            (x_api_key,)
        )
        user = cur.fetchone()

    if user is None:
        raise HTTPException(status_code=401, detail="Fel API-key")

    return user


@app.get("/")
def default_endpoint():
    return {"message": "ToDo API fungerar"}


@app.post("/setup")
def setup_test_data():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            INSERT INTO todo_users (username, api_key)
            VALUES ('aurora', 'test123')
            ON CONFLICT DO NOTHING;
        """)

        cur.execute("""
            INSERT INTO todo_categories (category_name)
            VALUES ('Work'), ('School'), ('Home')
            ON CONFLICT DO NOTHING;
        """)

    return {
        "message": "Testdata skapad",
        "api_key": "test123"
    }


@app.get("/me")
def read_me(user = Depends(get_user)):
    return user
@app.get("/todos")
def get_todos(user = Depends(get_user)):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT t.id, t.title, t.done, c.category_name
            FROM todo_tasks t
            JOIN todo_categories c ON t.category_id = c.id
            WHERE t.user_id = %s
        """, (user["id"],))

        todos = cur.fetchall()

    return todos


@app.post("/todos")
def create_todo(title: str, category_id: int, user = Depends(get_user)):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            INSERT INTO todo_tasks (user_id, category_id, title)
            VALUES (%s, %s, %s)
            RETURNING *
        """, (user["id"], category_id, title))

        new_todo = cur.fetchone()

    return new_todo
    
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, user = Depends(get_user)):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            DELETE FROM todo_tasks
            WHERE id = %s AND user_id = %s
        """, (todo_id, user["id"]))

    return {"message": "Task deleted"}


@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, user = Depends(get_user)):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            UPDATE todo_tasks
            SET done = TRUE
            WHERE id = %s AND user_id = %s
            RETURNING *
        """, (todo_id, user["id"]))

        updated = cur.fetchone()

    return updated