from flask import Flask, render_template, request, redirect, url_for, flash, abort
from models import (db, Pengguna, Pasien, KondisiMEdis, GolonganObat, Obat, Kriteria, NilaiKriteriaObat, Kontraindikasi, RiwayatRekomendasi)

import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///klinik_spk.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'sangat_aman(semoga_yaaa)'

db.init_app(app)

@app.route('/')
def dashboard():
    total_pasien = Pasien.query.count()
    total_obat = Obat.query.count()
    total_kriteria = Kriteria.query.count()
    total_rekomendasi = RiwayatRekomendasi.query.count()
    return render_template('dashboard.html', total_pasien=total_pasien, total_obat=total_obat, total_kriteria=total_kriteria, total_rekomendasi=total_rekomendasi)

@app.route('/spk', methods=['GET'])
def spk_page():
    pasien_list = Pasien.query.order_by(Pasien.nama).all()
    kriteria_list = Kriteria.query.order_by(Kriteria.id).all()
    return render_template('spk_start.html', pasien_list=pasien_list, kriteria_list=kriteria_list)

@app.route('/spk/compute', methods=['POST'])
def spk_compute():
    pasien_id = request.form.get('pasien_id')
    if not pasien_id:
        flash("Pasien belum dipilih")
        return redirect(url_for('spk_page'))
    
    pasien = Pasien.query.get_or_404(pasien_id)
    kriteria_list = Kriteria.query.all()
    
    bobot_input = {}
    for kriteria in kriteria_list:
        bobot_input[kriteria.id] = int(request.form.get(f'bobot_{kriteria.id}', kriteria.bobot_default))
        
    total_bobot = sum(bobot_input.values())
    bobot_normal = {k_id: w / total_bobot for k_id, w in bobot_input.items()}
    
    kondisi_pasien_ids = {kondisi.id for kondisi in pasien.kondisi_medis}
    obat_terkontraindikasi_ids = {
        k.obat_id for k in kontraindikasi.query.filter(Kontraindikasi.kondisi_id.in_(kondisi_pasien_ids)).all()
    }
    
    kandidat_obat = Obat.query.filter(~Obat.id.in_(obat_terkontraindikasi_ids)).all()
    if not kandidat_obat:
        flash("Tidak ada obat yang cocok atau semua obat merupakan kontraindikasi untuk pasien {pasien.nama}.", 'warning')
        return redirect(url_for('spk_page'))
    
    vektor_s = []
    for obat in kandidat_obat:
        s_i = 1.0
        for kriteria in kriteria_list:
            nilai_obj = obat.nilai_kriteria.filter_by(kriteria_id=kriteria.id).first()
            nilai = nilai_obj.nilai if nilai_obj and nilai_obj.nilai > 0 else 1.0
            
            bobot = bobot_normal[kriteria.id]
            
            if kriteria.tipe == 'cost':
                s_i *= (nilai ** -bobot)
            else:
                s_i *= (nilai ** bobot)
                
        vektor_s.append({'obat': obat, 's_value': s_i})
        
    total_s = sum(item['s_value'] for item in vektor_s)
    if total_s == 0:
        flash("Terjadi kesalahan dalam perhitungan, semua nilai S adalah nol.", 'danger')
        return redirect(url_for('spk_page'))
    
    hasil_akhir = []
    for item in vektor_s:
        v_i = item['s_value'] / total_s
        hasil_akhir.append({'obat': item['obat'], 'v_value': v_i})
        
    hasil_akhir.sort(key=lambda x: x['v_value'], reverse=True)
    
    pengguna_id = 1
    riwayat = RiwayatRekomendasi(
        pengguna_id=pengguna_id,
        pasien_id=pasien.id,
        bobot_input_json=json.dumps(bobot_input),
        hasil_output_json=json.dumps([{'obat': res['obat'].nama_generik, 'skor': res['v_value']} for res in hasil_akhir])
    )
    # ambil semua obat yang tidak memiliki kontraindikasi dengan kondisi medis pasien
    db.session.add(riwayat)
    db.session.commit()
    
    flash(f"Rekomendasi obat untuk pasien {pasien.nama} telah dihitung.", 'success')
    render_template('spk_result.html',
                    result=hasil_akhir,
                    pasien=pasien,
                    bobot_input=bobot_input,
                    kriteria_list=kriteria_list)

@app.route('/pasien', methods=['GET'])
def list_pasien():
    pasien_list = Pasien.query.all()
    return render_template('list_pasien.html', pasien_list=pasien_list)

@app.route('/pasien/add', methods=['GET', 'POST'])
def add_pasien():
    if request.method == 'POST':
        nama = request.form.get('nama')
        if nama:
            pasien_baru = Pasien(nama=nama, tanggal_lahir='2000-01-01', jenis_kelamin='Lainnya')
            db.session.add(pasien_baru)
            db.session.commit()
            flash('Pasien baru berhasil ditambahkan.', 'success')
            return redirect(url_for('list_pasien'))
        else:
            flash('Nama pasien wajib diisi.', 'danger')
            return redirect(url_for('add_pasien.html'))
        
        if __name__ == '__main__':
            with app.app_context():
                db.create_all()
            app.run(debug=True)