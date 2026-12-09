import os
from flask import Flask, request, redirect, render_template_string
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

db_url = os.environ.get("DATABASE_URL", "sqlite:///local.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
db = SQLAlchemy(app)


class Fikr(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ism = db.Column(db.String(50))
    matn = db.Column(db.String(300))


with app.app_context():
    db.create_all()

STIL = """
<style>
 *{box-sizing:border-box}
 body{margin:0;font-family:Arial,sans-serif;background:#f3f4f8;color:#222}
 header{background:#4f46e5;color:#fff;padding:24px 0;text-align:center}
 header h1{margin:0;font-size:30px}
 header p{margin:8px 0 0;opacity:.85}
 nav{background:#4338ca;text-align:center;padding:12px}
 nav a{color:#fff;text-decoration:none;margin:0 14px;font-weight:bold}
 .wrap{max-width:700px;margin:24px auto;padding:0 16px}
 .card{background:#fff;border-radius:12px;padding:20px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,.08)}
 input{width:100%;padding:12px;margin-bottom:12px;border:1px solid #ccc;border-radius:8px;font-size:16px}
 button{background:#4f46e5;color:#fff;border:0;padding:12px 28px;border-radius:8px;font-size:16px;cursor:pointer}
 button:hover{background:#4338ca}
 .fikr b{color:#4f46e5;font-size:18px}
 .fikr p{margin:8px 0 0}
 table{width:100%;border-collapse:collapse}
 th,td{padding:10px;border-bottom:1px solid #eee;text-align:left}
 th{background:#eef}
 footer{text-align:center;color:#888;padding:24px;font-size:14px}
</style>
"""

BOSH = """<!DOCTYPE html><html lang="uz"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fikrlar daftari</title>""" + STIL + """</head><body>
<header><h1>Fikrlar daftari</h1>
<p>Fikringizni qoldiring, u database'da saqlanadi</p></header>
<nav><a href="/">Bosh sahifa</a><a href="/baza">Database jadvali</a></nav>
<div class="wrap">
  <div class="card">
    <form method="post">
      <input name="ism" placeholder="Ismingiz" maxlength="50" required>
      <input name="matn" placeholder="Fikringiz" maxlength="300" required>
      <button>Yuborish</button>
    </form>
  </div>
  <h3>Barcha fikrlar ({{ fikrlar|length }})</h3>
  {% for f in fikrlar|reverse %}
    <div class="card fikr"><b>{{ f.ism }}</b><p>{{ f.matn }}</p></div>
  {% else %}
    <div class="card">Hali fikr yo'q. Birinchi bo'ling!</div>
  {% endfor %}
</div>
<footer>Flask + PostgreSQL · Render serverida joylashtirilgan</footer>
</body></html>"""

BAZA = """<!DOCTYPE html><html lang="uz"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Database jadvali</title>""" + STIL + """</head><body>
<header><h1>Database jadvali</h1>
<p>PostgreSQL, jadval nomi: fikr</p></header>
<nav><a href="/">Bosh sahifa</a><a href="/baza">Database jadvali</a></nav>
<div class="wrap"><div class="card">
  <table>
    <tr><th>id</th><th>ism</th><th>matn</th></tr>
    {% for q in qatorlar %}
      <tr><td>{{ q.id }}</td><td>{{ q.ism }}</td><td>{{ q.matn }}</td></tr>
    {% endfor %}
  </table>
  <p>Jami yozuvlar: {{ qatorlar|length }}</p>
</div></div>
<footer>Flask + PostgreSQL · Render serverida joylashtirilgan</footer>
</body></html>"""


@app.route("/", methods=["GET", "POST"])
def bosh():
    if request.method == "POST":
        db.session.add(Fikr(ism=request.form["ism"], matn=request.form["matn"]))
        db.session.commit()
        return redirect("/")
    return render_template_string(BOSH, fikrlar=Fikr.query.order_by(Fikr.id).all())


@app.route("/baza")
def baza():
    return render_template_string(BAZA, qatorlar=Fikr.query.order_by(Fikr.id).all())
