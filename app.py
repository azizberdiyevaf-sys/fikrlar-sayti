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

SAHIFA = """
<h1>Fikrlar daftari</h1>
<form method="post">
  <input name="ism" placeholder="Ismingiz" required>
  <input name="matn" placeholder="Fikringiz" required>
  <button>Yuborish</button>
</form>
<hr>
{% for f in fikrlar %}
  <p><b>{{ f.ism }}:</b> {{ f.matn }}</p>
{% endfor %}
"""

@app.route("/", methods=["GET", "POST"])
def bosh():
    if request.method == "POST":
        db.session.add(Fikr(ism=request.form["ism"], matn=request.form["matn"]))
        db.session.commit()
        return redirect("/")
    return render_template_string(SAHIFA, fikrlar=Fikr.query.all())
