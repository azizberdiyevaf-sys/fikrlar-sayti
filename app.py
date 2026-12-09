
@app.route("/baza")
def baza():
    qatorlar = Fikr.query.order_by(Fikr.id).all()
    html = "<h2>Jadval: fikr</h2><table border='1' cellpadding='6'>"
    html += "<tr><th>id</th><th>ism</th><th>matn</th></tr>"
    for q in qatorlar:
        html += f"<tr><td>{q.id}</td><td>{q.ism}</td><td>{q.matn}</td></tr>"
    html += "</table>"
    return html
