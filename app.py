import os
import io
import csv
from flask import Flask, request, redirect, render_template_string, Response, abort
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


XABARLAR = {
    "qoshildi": ("Xodim database'ga saqlandi.", "ok"),
    "yangilandi": ("Xodim ma'lumoti yangilandi.", "ok"),
    "ochirildi": ("Xodim o'chirildi.", "ok"),
    "xato": ("Ma'lumot to'liq emas yoki noto'g'ri kiritildi.", "xato"),
    "bolim_qoshildi": ("Yangi bo'lim saqlandi.", "ok"),
    "bolim_ochirildi": ("Bo'lim o'chirildi.", "ok"),
    "bolim_band": ("Bu bo'limda xodimlar bor, avval ularni boshqa bo'limga o'tkazing.", "xato"),
}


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
 nav a{color:#fff;text-decoration:none;margin:0 10px;font-weight:bold;display:inline-block;padding:2px 0}
 .wrap{max-width:960px;margin:24px auto;padding:0 16px}
 .card{background:#fff;border-radius:12px;padding:20px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,.08);overflow-x:auto}
 .stats{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px}
 .stat{flex:1;min-width:140px;background:#fff;border-radius:12px;padding:16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.08);font-size:14px;color:#555}
 .stat b{display:block;font-size:22px;color:#4f46e5;margin-top:6px}
 input[type=text],input[type=number],select{width:100%;padding:12px;margin-bottom:12px;border:1px solid #ccc;border-radius:8px;font-size:16px;background:#fff}
 .qator{display:flex;gap:10px;flex-wrap:wrap}
 .qator>*{flex:1;min-width:150px}
 button,.tugma{background:#4f46e5;color:#fff;border:0;padding:12px 24px;border-radius:8px;font-size:16px;cursor:pointer;text-decoration:none;display:inline-block}
 button:hover,.tugma:hover{background:#4338ca}
 .kichik{padding:6px 12px;font-size:14px}
 .xavf{background:#dc2626}
 .xavf:hover{background:#b91c1c}
 .oddiy{background:#6b7280}
 table{width:100%;border-collapse:collapse}
 th,td{padding:10px;border-bottom:1px solid #eee;text-align:left;white-space:nowrap}
 th{background:#eef}
 td form{display:inline}
 .xabar{padding:12px 16px;border-radius:8px;margin-bottom:16px}
 .xabar.ok{background:#dcfce7;color:#166534}
 .xabar.xato{background:#fee2e2;color:#991b1b}
 .bar-row{display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap}
 .bar-nom{width:230px;font-size:14px}
 .bar-fon{flex:1;min-width:120px;background:#e5e7eb;border-radius:6px;height:16px}
 .bar{background:#4f46e5;height:16px;border-radius:6px;min-width:2px}
 footer{text-align:center;color:#888;padding:24px;font-size:14px}
</style>
"""

BOSHI = """<!DOCTYPE html><html lang="uz"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ sarlavha }}</title>""" + STIL + """</head><body>
<header><h1>{{ sarlavha }}</h1><p>{{ tavsif }}</p></header>
<nav><a href="/">Xodimlar</a><a href="/bolimlar">Bo'limlar</a><a href="/baza">Database</a><a href="/eksport">Excel'ga yuklash</a></nav>
<div class="wrap">
{% if xabar %}<div class="xabar {{ xabar[1] }}">{{ xabar[0] }}</div>{% endif %}"""

OXIRI = """</div>
<footer>Flask + PostgreSQL · Render serverida joylashtirilgan</footer>
</body></html>"""

XODIMLAR = BOSHI + """
  <div class="stats">
    <div class="stat">Jami xodimlar<b>{{ jami }}</b></div>
    <div class="stat">O'rtacha maosh<b>{{ ortacha|pul }}</b></div>
    <div class="stat">Eng yuqori maosh<b>{{ eng_yuqori|pul }}</b></div>
    <div class="stat">Bo'limlar soni<b>{{ bolimlar|length }}</b></div>
  </div>

  <div class="card">
    <h3>Bo'limlar bo'yicha o'rtacha maosh</h3>
    {% for s in grafik %}
      <div class="bar-row">
        <span class="bar-nom">{{ s.nomi }} ({{ s.soni }} ta)</span>
        <div class="bar-fon"><div class="bar" style="width:{{ s.foiz }}%"></div></div>
        <span>{{ s.ortacha|pul }}</span>
      </div>
    {% endfor %}
  </div>

  <div class="card">
    <form method="get">
      <input type="text" name="q" value="{{ q }}" placeholder="Ism bo'yicha qidirish">
      <div class="qator">
        <select name="bolim">
          <option value="0">Barcha bo'limlar</option>
          {% for b in bolimlar %}
            <option value="{{ b.BolimID }}" {{ 'selected' if b.BolimID == tanlangan else '' }}>{{ b.BolimNomi }}</option>
          {% endfor %}
        </select>
        <select name="tartib">
          <option value="id" {{ 'selected' if tartib == 'id' else '' }}>Tartib: qo'shilgan vaqti</option>
          <option value="ism" {{ 'selected' if tartib == 'ism' else '' }}>Tartib: ism (A-Z)</option>
          <option value="maosh_kop" {{ 'selected' if tartib == 'maosh_kop' else '' }}>Tartib: maosh (ko'pdan kamga)</option>
          <option value="maosh_kam" {{ 'selected' if tartib == 'maosh_kam' else '' }}>Tartib: maosh (kamdan ko'pga)</option>
        </select>
      </div>
      <button>Ko'rsatish</button>
      <a class="tugma oddiy" href="/">Tozalash</a>
    </form>
  </div>

  <div class="card">
    <p>Ko'rsatilmoqda: <b>{{ royxat|length }}</b> ta xodim</p>
    <table>
      <tr><th>ID</th><th>F.I.SH</th><th>Lavozim</th><th>Bo'lim</th><th>Maosh</th><th>Amal</th></tr>
      {% for x in royxat %}
        <tr>
          <td>{{ x.XodimID }}</td><td>{{ x.FISH }}</td><td>{{ x.Lavozim }}</td>
          <td>{{ x.bolim.BolimNomi if x.bolim else '-' }}</td>
          <td>{{ x.Maosh|pul }} so'm</td>
          <td>
            <a class="tugma kichik" href="/tahrir/{{ x.XodimID }}">Tahrirlash</a>
            <form method="post" action="/ochirish/{{ x.XodimID }}" onsubmit="return confirm('Rostdan ham ochirasizmi?')">
              <button class="kichik xavf">O'chirish</button>
            </form>
          </td>
        </tr>
      {% else %}
        <tr><td colspan="6">Hech narsa topilmadi.</td></tr>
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

TAHRIR = BOSHI + """
  <div class="card">
    <form method="post">
      <input type="text" name="fish" value="{{ x.FISH }}" maxlength="150" required>
      <input type="text" name="lavozim" value="{{ x.Lavozim }}" maxlength="80" required>
      <select name="bolim_id" required>
        {% for b in bolimlar %}
          <option value="{{ b.BolimID }}" {{ 'selected' if b.BolimID == x.BolimID else '' }}>{{ b.BolimNomi }}</option>
        {% endfor %}
      </select>
      <input type="number" name="maosh" value="{{ x.Maosh }}" min="0" required>
      <button>Yangilash</button>
      <a class="tugma oddiy" href="/">Bekor qilish</a>
    </form>
  </div>
""" + OXIRI

BOLIMLAR = BOSHI + """
  <div class="card">
    <table>
      <tr><th>ID</th><th>Bo'lim nomi</th><th>Xodimlar soni</th><th>Amal</th></tr>
      {% for b in bolimlar %}
        <tr>
          <td>{{ b.BolimID }}</td><td>{{ b.BolimNomi }}</td><td>{{ b.xodimlar|length }}</td>
          <td>
            <form method="post" action="/bolim-ochirish/{{ b.BolimID }}" onsubmit="return confirm('Bolim ochirilsinmi?')">
              <button class="kichik xavf">O'chirish</button>
            </form>
          </td>
        </tr>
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


def forma_maydonlari():
    fish = request.form.get("fish", "").strip()[:150]
    lavozim = request.form.get("lavozim", "").strip()[:80]
    bolim_id = request.form.get("bolim_id", type=int)
    maosh = request.form.get("maosh", type=int)
    togri = bool(fish) and bolim_id is not None and maosh is not None \
        and maosh >= 0 and db.session.get(Bolim, bolim_id) is not None
    return togri, fish, lavozim, bolim_id, maosh


@app.route("/", methods=["GET", "POST"])
def xodimlar_sahifasi():
    if request.method == "POST":
        togri, fish, lavozim, bolim_id, maosh = forma_maydonlari()
        if togri:
            db.session.add(Xodim(FISH=fish, Lavozim=lavozim,
                                 BolimID=bolim_id, Maosh=maosh))
            db.session.commit()
            return redirect("/?xabar=qoshildi")
        return redirect("/?xabar=xato")

    q = request.args.get("q", "").strip()
    tanlangan = request.args.get("bolim", 0, type=int)
    tartib = request.args.get("tartib", "id")
    tartiblar = {
        "id": Xodim.XodimID,
        "ism": Xodim.FISH,
        "maosh_kop": Xodim.Maosh.desc(),
        "maosh_kam": Xodim.Maosh.asc(),
    }
    so = Xodim.query
    if q:
        so = so.filter(Xodim.FISH.ilike("%" + q + "%"))
    if tanlangan:
        so = so.filter(Xodim.BolimID == tanlangan)
    royxat = so.order_by(tartiblar.get(tartib, Xodim.XodimID)).all()

    ortacha = db.session.query(func.avg(Xodim.Maosh)).scalar() or 0
    eng_yuqori = db.session.query(func.max(Xodim.Maosh)).scalar() or 0

    satrlar = db.session.query(
        Bolim.BolimNomi, func.count(Xodim.XodimID), func.avg(Xodim.Maosh)
    ).outerjoin(Xodim, Xodim.BolimID == Bolim.BolimID) \
     .group_by(Bolim.BolimID, Bolim.BolimNomi).order_by(Bolim.BolimID).all()
    eng_katta = max([float(s[2] or 0) for s in satrlar] + [1])
    grafik = [{"nomi": s[0], "soni": s[1], "ortacha": float(s[2] or 0),
               "foiz": round(float(s[2] or 0) / eng_katta * 100)} for s in satrlar]

    return render_template_string(
        XODIMLAR, sarlavha="Xodimlar ro'yxati",
        tavsif="Access jadvallari asosida yaratilgan, ma'lumotlar PostgreSQL'da saqlanadi",
        royxat=royxat, q=q, tanlangan=tanlangan, tartib=tartib,
        jami=Xodim.query.count(), ortacha=ortacha, eng_yuqori=eng_yuqori,
        grafik=grafik, bolimlar=Bolim.query.order_by(Bolim.BolimID).all(),
        xabar=XABARLAR.get(request.args.get("xabar", "")))


@app.route("/tahrir/<int:xid>", methods=["GET", "POST"])
def tahrir(xid):
    x = db.session.get(Xodim, xid)
    if x is None:
        abort(404)
    if request.method == "POST":
        togri, fish, lavozim, bolim_id, maosh = forma_maydonlari()
        if togri:
            x.FISH, x.Lavozim, x.BolimID, x.Maosh = fish, lavozim, bolim_id, maosh
            db.session.commit()
            return redirect("/?xabar=yangilandi")
        return redirect("/?xabar=xato")
    return render_template_string(
        TAHRIR, sarlavha="Xodimni tahrirlash",
        tavsif="O'zgartirib, Yangilash tugmasini bosing",
        x=x, bolimlar=Bolim.query.order_by(Bolim.BolimID).all())


@app.route("/ochirish/<int:xid>", methods=["POST"])
def ochirish(xid):
    x = db.session.get(Xodim, xid)
    if x is not None:
        db.session.delete(x)
        db.session.commit()
    return redirect("/?xabar=ochirildi")


@app.route("/bolimlar", methods=["GET", "POST"])
def bolimlar_sahifasi():
    if request.method == "POST":
        nomi = request.form.get("nomi", "").strip()[:100]
        if nomi:
            db.session.add(Bolim(BolimNomi=nomi))
            db.session.commit()
            return redirect("/bolimlar?xabar=bolim_qoshildi")
        return redirect("/bolimlar?xabar=xato")
    return render_template_string(
        BOLIMLAR, sarlavha="Bo'limlar",
        tavsif="Har bir bo'limdagi xodimlar soni",
        bolimlar=Bolim.query.order_by(Bolim.BolimID).all(),
        xabar=XABARLAR.get(request.args.get("xabar", "")))


@app.route("/bolim-ochirish/<int:bid>", methods=["POST"])
def bolim_ochirish(bid):
    b = db.session.get(Bolim, bid)
    if b is not None:
        if b.xodimlar:
            return redirect("/bolimlar?xabar=bolim_band")
        db.session.delete(b)
        db.session.commit()
    return redirect("/bolimlar?xabar=bolim_ochirildi")


@app.route("/baza")
def baza():
    return render_template_string(
        BAZA, sarlavha="Database jadvallari",
        tavsif="PostgreSQL: bolimlar va xodimlar jadvallari",
        bolimlar=Bolim.query.order_by(Bolim.BolimID).all(),
        xodimlar=Xodim.query.order_by(Xodim.XodimID).all())


@app.route("/eksport")
def eksport():
    chiqish = io.StringIO()
    yozuvchi = csv.writer(chiqish)
    yozuvchi.writerow(["XodimID", "FISH", "Lavozim", "Bolim", "Maosh"])
    for x in Xodim.query.order_by(Xodim.XodimID).all():
        yozuvchi.writerow([x.XodimID, x.FISH, x.Lavozim,
                           x.bolim.BolimNomi if x.bolim else "", x.Maosh])
    malumot = "\ufeff" + chiqish.getvalue()
    return Response(
        malumot, mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=xodimlar.csv"})
