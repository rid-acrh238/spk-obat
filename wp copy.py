import os
import math
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'secret-key-aman'

db = SQLAlchemy(app)

# -----------------------------
# MODELS
# -----------------------------
class Drug(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class Criteria(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    weight = db.Column(db.Float, nullable=False)
    is_benefit = db.Column(db.Boolean, default=True)
    # property untuk normalisasi bobot
    norm_weight = None

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drug_id = db.Column(db.Integer, db.ForeignKey('drug.id'))
    criteria_id = db.Column(db.Integer, db.ForeignKey('criteria.id'))
    value = db.Column(db.Float, nullable=False)


# -----------------------------
# ROUTES
# -----------------------------

@app.before_first_request
def create_tables():
    db.create_all()


@app.route('/')
def index():
    drugs = Drug.query.all()
    criteria = Criteria.query.all()
    return render_template('index.html', drugs=drugs, criteria=criteria)


@app.route('/drug/add', methods=['POST'])
def add_drug():
    name = request.form.get('name')
    if not name:
        flash("Nama obat kosong")
    else:
        db.session.add(Drug(name=name))
        db.session.commit()
    return redirect(url_for('index'))


@app.route('/criteria/add', methods=['POST'])
def add_criteria():
    name = request.form.get('name')
    weight = float(request.form.get('weight', 0))
    is_benefit = request.form.get('is_benefit') == 'on'
    if not name or weight <= 0:
        flash("Nama atau bobot tidak valid")
    else:
        db.session.add(Criteria(name=name, weight=weight, is_benefit=is_benefit))
        db.session.commit()
    return redirect(url_for('index'))


@app.route('/score/add', methods=['POST'])
def add_score():
    drug_id = int(request.form.get('drug_id'))
    criteria_id = int(request.form.get('criteria_id'))
    value = float(request.form.get('value'))

    s_obj = Score.query.filter_by(drug_id=drug_id, criteria_id=criteria_id).first()
    if s_obj:
        s_obj.value = value
    else:
        s_obj = Score(drug_id=drug_id, criteria_id=criteria_id, value=value)
        db.session.add(s_obj)
    db.session.commit()
    return redirect(url_for('index'))


@app.route('/compute')
def compute():
    drugs = Drug.query.all()
    criteria = Criteria.query.all()
    if not drugs or not criteria:
        flash("Pastikan ada minimal 1 obat dan 1 kriteria beserta nilainya.")
        return redirect(url_for('index'))

    # normalisasi bobot
    total_weight = sum(c.weight for c in criteria)
    for c in criteria:
        c.norm_weight = c.weight / total_weight if total_weight > 0 else 0

    # ambil matrix nilai
    values = {}
    for d in drugs:
        values[d.id] = {}
        for c in criteria:
            score_obj = Score.query.filter_by(drug_id=d.id, criteria_id=c.id).first()
            values[d.id][c.id] = score_obj.value if score_obj else 0.0

    # cari max/min per kriteria
    max_per_crit = {}
    min_per_crit = {}
    for c in criteria:
        col_vals = [values[d.id][c.id] for d in drugs]
        max_per_crit[c.id] = max(col_vals) if col_vals else 1
        min_per_crit[c.id] = min(col_vals) if col_vals else 1

    # hitung S_i
    S = {}
    for d in drugs:
        product = 1.0
        for c in criteria:
            x = values[d.id][c.id]
            if c.is_benefit:
                denom = max_per_crit[c.id] if max_per_crit[c.id] != 0 else 1
                v = x / denom
            else:
                denom = x if x != 0 else 1e-9
                numer = min_per_crit[c.id] if min_per_crit[c.id] != 0 else 1
                v = numer / denom
            product *= math.pow(v, c.norm_weight)
        S[d.id] = product

    # normalisasi V
    sumS = sum(S.values()) or 1
    V = {d_id: S[d_id] / sumS for d_id in S}

    # hasil
    results = []
    for d in drugs:
        results.append({
            'drug': d,
            'S': S[d.id],
            'V': V[d.id]
        })

    results.sort(key=lambda x: x['V'], reverse=True)
    return render_template('compute.html', results=results)


if __name__ == '__main__':
    app.run(debug=True)
