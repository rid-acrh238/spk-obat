import os 
import math
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from models import db, Drug, Criteria, Score

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'selalu_aman(semoga)'

db.init_app(app)
init_routes(app)

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
