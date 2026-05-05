import os, psycopg

DATABASE_URL = os.getenv("DATABASE_URL")

def get_conn():
    return psycopg.connect(
        DATABASE_URL,
        autocommit=True,
        row_factory=psycopg.rows.dict_row
    )

def create_schema():
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS todo_users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR NOT NULL,
                    api_key VARCHAR
                );

                CREATE TABLE IF NOT EXISTS todo_categories (
                    id SERIAL PRIMARY KEY,
                    category_name VARCHAR NOT NULL
                );

                CREATE TABLE IF NOT EXISTS todo_tasks (
                    id SERIAL PRIMARY KEY,
                    user_id INT REFERENCES todo_users(id),
                    category_id INT REFERENCES todo_categories(id),
                    title VARCHAR NOT NULL,
                    done BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            print("Schema created!")

    except Exception as e:
        print(f"Error while creating schema: {e}")