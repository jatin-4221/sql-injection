from flask import Flask, request, g, jsonify
import sqlite3
import os

DB_PATH = "demo.db"
app = Flask(__name__)

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = sqlite3.connect(DB_PATH)
        g._database = db
    return db

@app.before_first_request
def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    db = sqlite3.connect(DB_PATH)
    cur = db.cursor()
    cur.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, age INTEGER);")
    cur.executemany("INSERT INTO users (username, age) VALUES (?, ?);", [
        ("alice", 30),
        ("bob", 25),
        ("charlie", 40),
    ])
    db.commit()
    db.close()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

# Vulnerable endpoint: concatenates the 'id' parameter directly into SQL
@app.route("/user")
def user():
    user_id = request.args.get("id", "")
    # Intentionally vulnerable string concatenation
    query = f"SELECT id, username, age FROM users WHERE id = '{user_id}';"
    try:
        cur = get_db().cursor()
        cur.execute(query)
        rows = cur.fetchall()
        return jsonify({
            "query": query,
            "rows": rows
        })
    except Exception as e:
        # Return the error string to make the vulnerability obvious in this demo
        return jsonify({
            "query": query,
            "error": str(e)
        }), 500

if __name__ == "__main__":
    app.run(port=5000, debug=True)
