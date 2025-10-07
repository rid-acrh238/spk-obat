from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Drug(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class Criteria(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    weight = db.Column(db.Float, nullable=False)
    is_benefit = db.Column(db.Boolean, default=True)
    norm_weight = None  # untuk normalisasi

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drug_id = db.Column(db.Integer, db.ForeignKey('drug.id'))
    criteria_id = db.Column(db.Integer, db.ForeignKey('criteria.id'))
    value = db.Column(db.Float, nullable=False)