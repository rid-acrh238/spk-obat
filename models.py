from flask import Flask 
from flask_sqlalchemy import SQLAlchemy
import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///klinik_spk.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Pengguna(db.Model):
    __tablename__ = 'pengguna'
    id = db.Column(db.Integer, primary_key=True)
    nama_lengkap = db.Column(db.String(150), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.String(20), nullable=False, default='apoteker')
    role = db.Column(db.String(20), nullable=False, default='apoteker')
    
    riwayat =db.relationship('RiwayatRekomendasi', backref='apoteker', lazy=True)
    
    def __repr__(self):
        return f'<Pengguna {self.username}>'


kondisi_pasien_table = db.Table('kondisi_pasien',
    db.Column('pasien_id', db.Integer, db.ForeignKey('pasien.id'), primary_key=True),
    db.Column('kondisi_id', db.Integer, db.ForeignKey('kondisi_medis.id'), primary_key=True)
              )

class Pasien(db.Model):
    __tablename__ = 'pasien'
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(150), nullable=False)
    tanggal_lahir = db.Column(db.Date, nullable=False)
    usia = db.Column(db.Integer, nullable=False)
    jenis_kelamin = db.Column(db.String(10), nullable=False)
    alamat = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    kondisi_medis = db.relationship('KondisiMedis', secondary=kondisi_pasien_table, back_populates='pasien')
    riwayat = db.relationship('RiwayatRekomendasi', backref='pasien', lazy=True)
    
    def __repr__(self):
        return f'<Pasien {self.nama_lengkap}>'

class KonidisiMedis(db.Model):
    __tablename__ = 'kondisi_medis'
    id = db.Column(db.Integer, primary_key=True)
    nama_kondisi = db.Column(db.String(100), unique=true, nullable=False)
    deskripsi = db.Column(db.Text, nullable=True)
    
    pasien = db.relationship('Pasien', secondary=kondisi_pasien_table, back_populates='kondisi_medis')
    
    def __repr__(self):
        return f'<KondisiMedis {self.nama_kondisi}>'

class GolonganObat(db.Model):
    __tablename__ = 'golongan_obat'
    id = db.Column(db.Integer, primary_key=True)
    nama_golongan = db.Column(db.String(100), unique=True, nullable=False)
    
    obat = db.relationship('Obat', backref='golongan', lazy=True)
    
    def __repr__(self):
        return self.nama_golongan

class Obat(db.Model):
    __tablename__ = 'obat'
    id = db.Column(db.Integer, primary_key=True)
    nama_generik = db.Column(db.String(100), unique=True, nullable=False)
    
    golongan_id = db.Column(db.Integer, db.ForeignKey('golongan_obat.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    nilai_kriteria = db.relationship('NilaiKriteriaObat', backref='obat', lazy='dynamic', cascade="all, delete-orphan")
    riwayat = db.relationship('RiwayatRekomendasi', backref='obat', lazy=True)
    
    def __repr__(self):
        return f'<Obat {self.nama_generik}>'
    
class Kriteria(db.Model):
    __tablename__ = 'kriteria'
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(50), unique=True, nullable=False)
    tipe = db.Column(db.String(10), nullable=False)  # 'benefit' atau 'cost'
    bobot_default = db.Column(db.Integer, nullable=False, default=50)  # True jika benefit, False jika cost
    
    
    def __repr__(self):
        return f'<Kriteria {self.nama}>'
    
class NilaiKriteriaObat(db.Model):
    __tablename__ = 'nilai_kriteria_obat'
    id = db.Column(db.Integer, primary_key=True)
    nilai = db.Column(db.Float, nullable=False)
    
    obat_id = db.Column(db.Integer, db.ForeignKey('obat.id'), nullable=False)
    kriteria_id = db.Column(db.Integer, db.ForeignKey('kriteria.id'), nullable=False)
    
    kriteria = db.relationship('Kriteria')
    

class Kontraindikasi(db.Model):
    __tablename__ = 'kontraindikasi'
    id = db.Column(db.Integer, primary_key=True)
    alasan = db.Column(db.text, nullable=True)   
    
    obat_id = db.Column(db.Integer, db.ForeignKey('obat.id'), nullable=False)
    kondisi_id = db.Column(db.Integer, db.ForeignKey('kondisi_medis.id'), nullable=False)
    
    obat = db.relationship('Obat')
    kondisi = db.relationship('KondisiMedis')
    
class RiwayatRekomendasi(db.Model):
    __tablename__ = 'riwayat_rekomendasi'
    id = db.Column(db.Integer, primary_key=True)
    tanggal = db.Column(db.DateTime, nullable=False, default=datetime.datetime.utcnow)
    
    bobot_input_json = db.Column(db.text, nullable=False)
    
    hasil_output_json = db.Column(db.Text, nullable=False)
    
    catatan_apoteker = db.Column(db.text, nullable=True)
    # Simpan hasil akhir rekomendasi sebagai teks
    pengguna_id = db.Column(db.Integer, db.ForeignKey('pengguna.id'), nullable=False)
    pasien_id = db.Column(db.Integer, db.ForeignKey('pasien.id'), nullable=False)
    
    pasien = db.realtionship('Pasien')
    