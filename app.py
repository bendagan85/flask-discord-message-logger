from flask import Flask , render_template, request, redirect ,jsonify , render_template_string
import sqlite3
import requests, os
from datetime import datetime, timedelta

DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL") or "removed my link so i dont get spammed (paste your webhook to try)"

def send_to_discord(text: str) -> bool:
    if not DISCORD_WEBHOOK_URL or not text:
        return False
    if len(text) > 2000:
        text = text[:1997] + "..."
    try:
        r = requests.post(DISCORD_WEBHOOK_URL, json={"content": text}, timeout=6)
        return 200 <= r.status_code < 300
    except Exception:
        return False






HTML = r"""<!doctype html>
<html lang="he" dir="rtl">
<head>
  <meta charset="utf-8" />
  <title>First Mission</title>
  <style>
    body { font-family: system-ui, Arial, sans-serif; margin: 2rem; }
    textarea { width: 100%; max-width: 700px; }
    pre { background: #f6f6f6; padding: 1rem; overflow: auto; }
    button, a.button { padding: .5rem 1rem; border: 1px solid #ddd; border-radius: 6px; text-decoration: none; }
    a.button { display: inline-block; }
  </style>
</head>
<body>
  <h1>שליחת הודעה</h1>

  <form id="form">
    <textarea id="msg" rows="6" cols="60" placeholder="כתוב כאן כל טקסט..."></textarea><br><br>
    <button type="submit">שליחה</button>
  </form>

  <h3>תשובת השרת:</h3>
  <pre id="out">(טרם נשלח)</pre>

  <hr>
  <p>
    <a class="button" href="/messages/view">הצג תכתובות מה־30 הדקות האחרונות</a>
  </p>

  <script>
  document.getElementById('form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const box = document.getElementById('msg');
    const text = box.value;

    const res = await fetch('/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ message: text })
    });

    const data = await res.json();
    document.getElementById('out').textContent = JSON.stringify(data, null, 2);

    box.value = '';
    box.focus();
  });
  </script>
</body>
</html>"""




RECENT_HTML = r"""<!doctype html>
<html lang="he" dir="rtl"><meta charset="utf-8">
<title>התכתובות – 30 דקות אחרונות</title>
<h1>התכתובות – 30 דקות אחרונות</h1>
<p><a href="/">← חזרה לעמוד הראשי</a></p>
<table border="1" cellpadding="6" cellspacing="0">
  <thead>
    <tr><th>ID</th><th>טקסט</th><th>זמן יצירה (UTC)</th></tr>
  </thead>
  <tbody>
  {% for r in items %}
    <tr>
      <td>{{ r['id'] }}</td>
      <td>{{ r['text'] }}</td>
      <td>{{ r['created_at'] }}</td>
    </tr>
  {% else %}
    <tr><td colspan="3">אין התכתובות ב-30 דקות האחרונות</td></tr>
  {% endfor %}
  </tbody>
</table>
</html>"""










conn = sqlite3.connect("project.db")
cursor = conn.cursor()
cursor.execute("""
                   CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            
        )
    """)
conn.commit()
conn.close()

def add_to_data_base(data):
    text = data["message"]
    conn = sqlite3.connect("project.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (text) VALUES (?)", (text,))

    conn.commit()
    conn.close()


def list_recent_messages(minutes: int = 30):
    cutoff = (datetime.utcnow() - timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect("project.db")
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, text, created_at FROM messages WHERE created_at >= ? ORDER BY created_at DESC",
        (cutoff,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def purge_old_messages(minutes: int = 30):
    cutoff = (datetime.utcnow() - timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect("project.db")
    conn.execute("DELETE FROM messages WHERE created_at < ?", (cutoff,))
    conn.commit()
    conn.close()






app = Flask(__name__)

@app.route("/messages/view", methods=["GET"])
def messages_view():
    purge_old_messages(30)              
    data = list_recent_messages(30)     
    return render_template_string(RECENT_HTML, items=data), 200



@app.route("/", methods=["GET","POST"])
def enter():
    if request.method == "GET":
        return HTML,200
        
    try:
        data = request.get_json(silent=True) or {}
        text = data["message"]          
        add_to_data_base(data)          
        send_to_discord(text)       
        
    except Exception:
        return jsonify({
            "error":"wrong format used",
            "message": "send json in the following format:",
            "right_format":{"message":"your text"},
            "guide":"press f5 and try again"

        }),400
    return jsonify({"status":"got your text",
                    "want to add more text?": "press f5 and enter your additional text"}),201

app.run()




    



