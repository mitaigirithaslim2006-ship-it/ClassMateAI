from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            answer TEXT
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM responses")
    if cursor.fetchone()[0] == 0:
        data = [
            ("exam", "The next internal exam starts on March 15th."),
            ("hod", "The HOD of CSE is Dr. Ramesh Kumar."),
            ("subjects", "Data Structures, DBMS, OS, and Computer Networks.")
        ]
        cursor.executemany("INSERT INTO responses (question, answer) VALUES (?, ?)", data)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get", methods=["POST"])
def chatbot():
    user_msg = request.json["message"].lower()

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT answer FROM responses WHERE question LIKE ?", ('%' + user_msg + '%',))
    result = cursor.fetchone()
    conn.close()

    if result:
        return jsonify({"reply": result[0]})
    else:
        return jsonify({"reply": "Sorry, I don't understand. Please contact admin."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
