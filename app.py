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

    # Clear old data every time app starts
    cursor.execute("DELETE FROM responses")

    data = [
        ("exam", "The internal exam is on 16th March."),
        ("hod", "The HOD of CSE is Yakhoob Ali Sir."),
        ("subjects", "The subjects are NLP, CC, ML, CNS, STM and RES.")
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

    # Smarter matching (works for full sentences too)
    cursor.execute(
        "SELECT answer FROM responses WHERE ? LIKE '%' || question || '%'",
        (user_msg,)
    )

    result = cursor.fetchone()
    conn.close()

    if result:
        return jsonify({"reply": result[0]})
    else:
        return jsonify({"reply": "Sorry, I don't understand. Please contact admin."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

