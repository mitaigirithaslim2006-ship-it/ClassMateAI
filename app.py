

from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class TEXT,
            question TEXT,
            answer TEXT
        )
    """)

    # Clear old data every time app starts
    cursor.execute("DELETE FROM responses")

    data = [
        # CSE Data
        ("cse", "exam", "CSE internal exam is on 16th March."),
        ("cse", "hod", "CSE HOD is Yakhoob Ali Sir."),
        ("cse", "subjects", "CSE subjects are NLP, CC, ML, CNS, STM and RES."),

        # CSE AI & ML Data
        ("cse-ai&ml", "exam", "CSE AI&ML internal exam is on 18th March."),
        ("cse-ai&ml", "hod", "CSE AI&ML HOD is Yakhoob Ali Sir."),
        ("cse-ai&ml", "subjects", "CSE AI&ML subjects are RS, RES, CC for AI, FS AI DEVELOPMENT, BD and SNA.")
    ]

    cursor.executemany(
        "INSERT INTO responses (class, question, answer) VALUES (?, ?, ?)",
        data
    )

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

    words = user_msg.split()

    if len(words) >= 2:
        class_name = words[0]  # first word must be class
        question_part = user_msg

        cursor.execute(
            "SELECT answer FROM responses WHERE class=? AND ? LIKE '%' || question || '%'",
            (class_name, question_part)
        )

        result = cursor.fetchone()
    else:
        result = None

    conn.close()

    if result:
        return jsonify({"reply": result[0]})
    else:
        return jsonify({
            "reply": "Please type like: cse exam OR cse-ai&ml subjects"
        })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
