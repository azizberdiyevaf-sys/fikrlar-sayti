import os
from flask import Flask, request, redirect, render_template_string
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

app = Flask(__name__)

db_url = os.environ.get("DATABASE_URL", "sqlite:///local.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
db = SQLAlchemy(app)


class Bolim(db.Model):
    __tablename__ = "bolimlar"
    BolimID = db.Column(db.Integer, primary_key=True)
    BolimNomi = db.Column(db.String(100), nullable=False)
    xodimlar = db.relationship("Xodim", backref="bolim")


class Xodim(db.Model):
    __tablename__ = "xodimlar"
    XodimID = db.Column(db.Integer, primary_key=True)
    FISH = db.Column(db.String(150), nullable=False)
    Lavozim = db.Column(db.String(80))
    BolimID = db.Column(db.Integer, db.ForeignKey("bolimlar.BolimID"))
    Maosh = db.Column(db.Integer)


def boshlangich_malumot():
    if Bolim.query.count() > 0:
        return
    nomlar = [
        "Axborot texnologiyalari",
        "Matematika va informatika",
        "Iqtisodiyot va boshqaruv",
        "Xorijiy tillar",
        "Kadrlar bo‘limi",
    ]
    bolimlar = {}
    for n in nomlar:
        b = Bolim(BolimNomi=n)
        db.session.add(b)
        bolimlar[n] = b
    db.session.flush()
    xodimlar = [
        ("Karimov Sardor Alisherovich", "Dotsent", "Axborot texnologiyalari", 7200000),
        ("Jo‘rayeva Madina Botirovna", "Katta o'qituvchi", "Matematika va informatika", 5800000),
        ("Qodirov Jasur Rustamovich", "Assistent", "Axborot texnologiyalari", 4200000),
        ("Nurmatova Zilola Anvarovna", "Professor", "Xorijiy tillar", 5900000),
    ]
    for fish, lavozim, bolim_nomi, maosh in xodimlar:
        db.session.add(Xodim(FISH=fish, Lavozim=lavozim,
                             BolimID=bolimlar[bolim_nomi].BolimID, Maosh=maosh))
    db.session.commit()


with app.app_context():
    db.create_all()
    boshlangich_malumot()


@app.template_filter("pul")
def pul(v):
    return "{:,.0f}".format(v or 0).replace(",", " ")


STIL = """
<style>
 *{box-sizing:border-box}
 body{margin:0;font-family:Arial,sans-serif;background:#f3f4f8;color:#222}
 header{background:#4f46e5;color:#fff;padding:24px 12px;text-align:center}
 header h1{margin:0;font-size:30px}
 header p{margin:8px 0 0;opacity:.85}
 nav{background:#4338ca;text-align:center;padding:12px}
 nav a{color:#fff;text-decoration:none;margin:0 12px;font-weight:bold}
 .wrap{max-width:900px;margin:24px auto;padding:0 16px}
 .card{background:#fff;border-radius:12px;padding:20px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,.08);overflow-x:auto}
 .stats{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px}
 .stat{flex:1;min-width:150px;background:#fff;border-radius:12px;padding:16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.08)}
 .stat b{display:block;font-size:24px;color:#4f46e5;margin-top:6px}
 input[type=text],input[type=number],select{width:100%;padding:12px;margin-bottom:12px;border:1px solid #ccc;border-radius:8px;font-size:16px;background:#fff}
 button{background:#4f46e5;color:#fff;border:0;padding:12px 28px;border-radius:8px;font-size:16px;cursor:pointer}
 button:hover{background:#4338ca}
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
<nav><a href="/">Xodimlar</a><a href="/bolimlar">Bo'limlar</a><a href="/baza">Database</a></nav>
<div class="wrap">"""

OXIRI = """</div>
<footer>Flask + PostgreSQL · Render serverida joylashtirilgan</footer>
</body></html>"""

XODIMLAR = BOSHI + """
  <div class="stats">
    <div class="stat">Jami xodimlar<b>{{ jami }}</b></div>
    <div class="stat">O'rtacha maosh<b>{{ ortacha|pul }}</b></div>
    <div class="stat">Bo'limlar soni<b>{{ bolimlar|length }}</b></div>
  </div>
  <div class="card">
    <form method="get">
      <input type="text" name="q" value="{{ q }}" placeholder="Ism bo'yicha qidirish">
      <button>Qidirish</button>
    </form>
  </div>
  <div class="card">
    <table>
      <tr><th>ID</th><th>F.I.SH</th><th>Lavozim</th><th>Bo'lim</th><th>Maosh</th></tr>
      {% for x in royxat %}
        <tr>
          <td>{{ x.XodimID }}</td><td>{{ x.FISH }}</td><td>{{ x.Lavozim }}</td>
          <td>{{ x.bolim.BolimNomi if x.bolim else '-' }}</td>
          <td>{{ x.Maosh|pul }} so'm</td>
        </tr>
      {% else %}
        <tr><td colspan="5">Hech narsa topilmadi.</td></tr>
      {% endfor %}
    </table>
  </div>
  <div class="card">
    <h3>Yangi xodim qo'shish</h3>
    <form method="post">
      <input type="text" name="fish" placeholder="F.I.SH" maxlength="150" required>
      <input type="text" name="lavozim" placeholder="Lavozim" maxlength="80" required>
      <select name="bolim_id" required>
        {% for b in bolimlar %}
          <option value="{{ b.BolimID }}">{{ b.BolimNomi }}</option>
        {% endfor %}
      </select>
      <input type="number" name="maosh" placeholder="Maosh (so'm)" min="0" required>
      <button>Saqlash</button>
    </form>
  </div>
""" + OXIRI

BOLIMLAR = BOSHI + """
  <div class="card">
    <table>
      <tr><th>ID</th><th>Bo'lim nomi</th><th>Xodimlar soni</th></tr>
      {% for b in bolimlar %}
        <tr><td>{{ b.BolimID }}</td><td>{{ b.BolimNomi }}</td><td>{{ b.xodimlar|length }}</td></tr>
      {% endfor %}
    </table>
  </div>
  <div class="card">
    <h3>Yangi bo'lim qo'shish</h3>
    <form method="post">
      <input type="text" name="nomi" placeholder="Bo'lim nomi" maxlength="100" required>
      <button>Saqlash</button>
    </form>
  </div>
""" + OXIRI

BAZA = BOSHI + """
  <div class="card">
    <h3>Jadval: bolimlar</h3>
    <table>
      <tr><th>BolimID</th><th>BolimNomi</th></tr>
      {% for b in bolimlar %}
        <tr><td>{{ b.BolimID }}</td><td>{{ b.BolimNomi }}</td></tr>
      {% endfor %}
    </table>
    <p>Jami yozuvlar: {{ bolimlar|length }}</p>
  </div>
  <div class="card">
    <h3>Jadval: xodimlar</h3>
    <table>
      <tr><th>XodimID</th><th>FISH</th><th>Lavozim</th><th>BolimID</th><th>Maosh</th></tr>
      {% for x in xodimlar %}
        <tr><td>{{ x.XodimID }}</td><td>{{ x.FISH }}</td><td>{{ x.Lavozim }}</td><td>{{ x.BolimID }}</td><td>{{ x.Maosh }}</td></tr>
      {% endfor %}
    </table>
    <p>Jami yozuvlar: {{ xodimlar|length }}</p>
  </div>
""" + OXIRI


@app.route("/", methods=["GET", "POST"])
def xodimlar_sahifasi():
    if request.method == "POST":
        fish = request.form.get("fish", "").strip()[:150]
        lavozim = request.form.get("lavozim", "").strip()[:80]
        bolim_id = request.form.get("bolim_id", type=int)
        maosh = request.form.get("maosh", type=int)
        if fish and bolim_id and maosh is not None and maosh >= 0 \
                and db.session.get(Bolim, bolim_id):
            db.session.add(Xodim(FISH=fish, Lavozim=lavozim,
                                 BolimID=bolim_id, Maosh=maosh))
            db.session.commit()
        return redirect("/")
    q = request.args.get("q", "").strip()
    so = Xodim.query
    if q:
        so = so.filter(Xodim.FISH.ilike("%" + q + "%"))
    royxat = so.order_by(Xodim.XodimID).all()
    ortacha = db.session.query(func.avg(Xodim.Maosh)).scalar() or 0
    return render_template_string(
        XODIMLAR, sarlavha="Xodimlar ro'yxati",
        tavsif="Access jadvallari asosida yaratilgan, ma'lumotlar PostgreSQL'da saqlanadi",
        royxat=royxat, q=q, jami=Xodim.query.count(), ortacha=ortacha,
        bolimlar=Bolim.query.order_by(Bolim.BolimID).all())


@app.route("/bolimlar", methods=["GET", "POST"])
def bolimlar_sahifasi():
    if request.method == "POST":
        nomi = request.form.get("nomi", "").strip()[:100]
        if nomi:
            db.session.add(Bolim(BolimNomi=nomi))
            db.session.commit()
        return redirect("/bolimlar")
    return render_template_string(
        BOLIMLAR, sarlavha="Bo'limlar",
        tavsif="Har bir bo'limdagi xodimlar soni",
        bolimlar=Bolim.query.order_by(Bolim.BolimID).all())


@app.route("/baza")
def baza():
    return render_template_string(
        BAZA, sarlavha="Database jadvallari",
        tavsif="PostgreSQL: bolimlar va xodimlar jadvallari",
        bolimlar=Bolim.query.order_by(Bolim.BolimID).all(),
        xodimlar=Xodim.query.order_by(Xodim.XodimID).all())
