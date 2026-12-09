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


class Natija(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ism = db.Column(db.String(50))
    ball = db.Column(db.Integer)
    jami = db.Column(db.Integer)


with app.app_context():
    db.create_all()

SAVOLLAR = [
    {"savol": "x² funksiyaning hosilasi nimaga teng?",
     "variantlar": ["x", "2x", "x²", "2"], "togri": 1},
    {"savol": "∫ 2x dx integral nimaga teng?",
     "variantlar": ["x² + C", "2x² + C", "x + C", "2 + C"], "togri": 0},
    {"savol": "Lagranj interpolyatsiyasida n+1 ta tugun bo'lsa, polinom darajasi eng ko'pi bilan nechta?",
     "variantlar": ["n + 1", "n", "n - 1", "2n"], "togri": 1},
    {"savol": "sin²x + cos²x nimaga teng?",
     "variantlar": ["0", "2", "1", "sin 2x"], "togri": 2},
    {"savol": "2 ning 5-darajasi nimaga teng?",
     "variantlar": ["10", "25", "32", "64"], "togri": 2},
    {"savol": "Python'da ro'yxat (list) qaysi qavs bilan yoziladi?",
     "variantlar": ["()", "[]", "{}", "<>"], "togri": 1},
]

STIL = """
<style>
 *{box-sizing:border-box}
 body{margin:0;font-family:Arial,sans-serif;background:#f3f4f8;color:#222}
 header{background:#4f46e5;color:#fff;padding:24px 12px;text-align:center}
 header h1{margin:0;font-size:30px}
 header p{margin:8px 0 0;opacity:.85}
 nav{background:#4338ca;text-align:center;padding:12px}
 nav a{color:#fff;text-decoration:none;margin:0 12px;font-weight:bold}
 .wrap{max-width:700px;margin:24px auto;padding:0 16px}
 .card{background:#fff;border-radius:12px;padding:20px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,.08)}
 input[type=text]{width:100%;padding:12px;margin-bottom:12px;border:1px solid #ccc;border-radius:8px;font-size:16px}
 input[type=radio]{width:auto;margin:0 10px 0 0}
 .var{display:block;padding:10px;margin-top:8px;border:1px solid #e5e7eb;border-radius:8px;cursor:pointer}
 .var:hover{background:#eef}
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

BOSHI = """<!DOCTYPE html><html lang="uz"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ sarlavha }}</title>""" + STIL + """</head><body>
<header><h1>{{ sarlavha }}</h1><p>{{ tavsif }}</p></header>
<nav><a href="/">Fikrlar</a><a href="/viktorina">Viktorina</a><a href="/reyting">Reyting</a><a href="/baza">Database</a></nav>
<div class="wrap">"""

OXIRI = """</div>
<footer>Flask + PostgreSQL · Render serverida joylashtirilgan</footer>
</body></html>"""

FIKRLAR = BOSHI + """
  <div class="card">
    <form method="post">
      <input type="text" name="ism" placeholder="Ismingiz" maxlength="50" required>
      <input type="text" name="matn" placeholder="Fikringiz" maxlength="300" required>
      <button>Yuborish</button>
    </form>
  </div>
  <h3>Barcha fikrlar ({{ fikrlar|length }})</h3>
  {% for f in fikrlar|reverse %}
    <div class="card fikr"><b>{{ f.ism }}</b><p>{{ f.matn }}</p></div>
  {% else %}
    <div class="card">Hali fikr yo'q. Birinchi bo'ling!</div>
  {% endfor %}
""" + OXIRI

VIKTORINA = BOSHI + """
  <form method="post">
    <div class="card">
      <input type="text" name="ism" placeholder="Ismingizni yozing" maxlength="50" required>
    </div>
    {% for i, s in savollar %}
      <div class="card">
        <b>{{ i + 1 }}. {{ s.savol }}</b>
        {% for v in s.variantlar %}
          <label class="var"><input type="radio" name="s{{ i }}" value="{{ loop.index0 }}" required>{{ v }}</label>
        {% endfor %}
      </div>
    {% endfor %}
    <button>Natijani yuborish</button>
  </form>
""" + OXIRI

REYTING = BOSHI + """
  {% if oxirgi %}
    <div class="card"><b>{{ oxirgi.ism }}</b>, sizning natijangiz: {{ oxirgi.ball }} / {{ oxirgi.jami }}</div>
  {% endif %}
  <div class="card">
    <table>
      <tr><th>O'rin</th><th>Ism</th><th>Ball</th></tr>
      {% for n in natijalar %}
        <tr><td>{{ loop.index }}</td><td>{{ n.ism }}</td><td>{{ n.ball }} / {{ n.jami }}</td></tr>
      {% else %}
        <tr><td colspan="3">Hali natija yo'q. Birinchi bo'ling!</td></tr>
      {% endfor %}
    </table>
  </div>
  <p><a href="/viktorina"><button type="button">Viktorinani yechish</button></a></p>
""" + OXIRI

BAZA = BOSHI + """
  <div class="card">
    <h3>Jadval: fikr</h3>
    <table>
      <tr><th>id</th><th>ism</th><th>matn</th></tr>
      {% for q in fikrlar %}
        <tr><td>{{ q.id }}</td><td>{{ q.ism }}</td><td>{{ q.matn }}</td></tr>
      {% endfor %}
    </table>
    <p>Jami yozuvlar: {{ fikrlar|length }}</p>
  </div>
  <div class="card">
    <h3>Jadval: natija</h3>
    <table>
      <tr><th>id</th><th>ism</th><th>ball</th><th>jami</th></tr>
      {% for n in natijalar %}
        <tr><td>{{ n.id }}</td><td>{{ n.ism }}</td><td>{{ n.ball }}</td><td>{{ n.jami }}</td></tr>
      {% endfor %}
    </table>
    <p>Jami yozuvlar: {{ natijalar|length }}</p>
  </div>
""" + OXIRI


@app.route("/", methods=["GET", "POST"])
def bosh():
    if request.method == "POST":
        db.session.add(Fikr(ism=request.form["ism"], matn=request.form["matn"]))
        db.session.commit()
        return redirect("/")
    return render_template_string(
        FIKRLAR, sarlavha="Fikrlar daftari",
        tavsif="Fikringizni qoldiring, u database'da saqlanadi",
        fikrlar=Fikr.query.order_by(Fikr.id).all())


@app.route("/viktorina", methods=["GET", "POST"])
def viktorina():
    if request.method == "POST":
        ism = request.form.get("ism", "").strip()[:50] or "Mehmon"
        ball = 0
        for i, s in enumerate(SAVOLLAR):
            if request.form.get("s" + str(i)) == str(s["togri"]):
                ball += 1
        n = Natija(ism=ism, ball=ball, jami=len(SAVOLLAR))
        db.session.add(n)
        db.session.commit()
        return redirect("/reyting?oxirgi=" + str(n.id))
    return render_template_string(
        VIKTORINA, sarlavha="Matematik viktorina",
        tavsif="6 ta savol. Ismingizni yozing va bilimingizni sinang!",
        savollar=list(enumerate(SAVOLLAR)))


@app.route("/reyting")
def reyting():
    oxirgi = None
    oid = request.args.get("oxirgi", "")
    if oid.isdigit():
        oxirgi = db.session.get(Natija, int(oid))
    natijalar = Natija.query.order_by(Natija.ball.desc(), Natija.id).limit(20).all()
    return render_template_string(
        REYTING, sarlavha="Reyting jadvali",
        tavsif="Eng yaxshi 20 ta natija",
        natijalar=natijalar, oxirgi=oxirgi)


@app.route("/baza")
def baza():
    return render_template_string(
        BAZA, sarlavha="Database jadvallari",
        tavsif="PostgreSQL: fikr va natija jadvallari",
        fikrlar=Fikr.query.order_by(Fikr.id).all(),
        natijalar=Natija.query.order_by(Natija.id).all())
