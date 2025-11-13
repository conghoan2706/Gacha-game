from flask import Flask, render_template, jsonify, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import random

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- MODEL CSDL ---
class NhanVat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ten = db.Column(db.String(100), nullable=False)
    do_hiem = db.Column(db.Integer, nullable=False)
    loai = db.Column(db.String(20), nullable=False) # 'gioi_han' hoặc 'thuong'
    biet_danh = db.Column(db.String(100))   # <-- added
    chuc_vu = db.Column(db.String(100))     # <-- added

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

# --- ROUTES (API ENDPOINTS) ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/roll', methods=['POST'])
def roll_gacha():
    trang_thai = request.json
    ket_qua_quay = buoc_nhay_mot_lan_web(trang_thai)
    return jsonify({
        'ket_qua': ket_qua_quay,
        'trang_thai_moi': trang_thai
    })

# --- HÀM LOGIC GACHA ---
def buoc_nhay_mot_lan_web(trang_thai):
    # --- CÁC HẰNG SỐ (Không đổi) ---
    BASE_RATE_5_SAO = 0.006
    RATE_4_SAO = 0.051
    PITY_CUNG_5_SAO = 90
    PITY_MEM_5_SAO_START = 74
    PITY_CUNG_4_SAO = 10

    # --- TĂNG PITY VÀ TÍNH XÁC SUẤT (Không đổi) ---
    trang_thai["pity_5_sao"] += 1
    trang_thai["pity_4_sao"] += 1
    xac_suat_5_sao_hien_tai = BASE_RATE_5_SAO
    if trang_thai["pity_5_sao"] >= PITY_MEM_5_SAO_START:
        xac_suat_5_sao_hien_tai += (trang_thai["pity_5_sao"] - (PITY_MEM_5_SAO_START - 1)) * 0.06
    roll = random.random()

    # --- SỬA LỖI: DÙNG CẤU TRÚC IF / ELIF / ELSE ---
    # Bắt đầu kiểm tra từ độ hiếm cao nhất
    if roll < xac_suat_5_sao_hien_tai or trang_thai["pity_5_sao"] == PITY_CUNG_5_SAO:
        # LOGIC 5 SAO (Không đổi)
        trang_thai["pity_5_sao"] = 0
        if trang_thai["duoc_bao_dam"]:
            trang_thai["duoc_bao_dam"] = False
            nv_gioi_han = NhanVat.query.filter_by(do_hiem=5, loai='gioi_han').order_by(db.func.random()).first()
            return nv_gioi_han.to_dict() if nv_gioi_han else {"ten": "Lỗi: Không có NV giới hạn trong CSDL", "do_hiem": 5}
        else:
            if random.random() < 0.5:
                nv_gioi_han = NhanVat.query.filter_by(do_hiem=5, loai='gioi_han').order_by(db.func.random()).first()
                return nv_gioi_han.to_dict() if nv_gioi_han else {"ten": "Lỗi: Không có NV giới hạn trong CSDL", "do_hiem": 5}
            else:
                trang_thai["duoc_bao_dam"] = True
                nv_thuong = NhanVat.query.filter_by(do_hiem=5, loai='thuong').order_by(db.func.random()).first()
                return nv_thuong.to_dict() if nv_thuong else {"ten": "Lỗi: Không có NV thường trong CSDL", "do_hiem": 5}
    
    # Chỉ kiểm tra 4 sao NẾU không trúng 5 sao
    elif trang_thai["pity_4_sao"] == PITY_CUNG_4_SAO or roll < BASE_RATE_5_SAO + RATE_4_SAO:
        trang_thai["pity_4_sao"] = 0
        return {"ten": "Vật phẩm 4 sao", "do_hiem": 4}
        
    # Trường hợp còn lại mặc định là 3 sao
    else:
        return {"ten": "Vật phẩm 3 sao", "do_hiem": 3}
# --- ROUTES CHO TRANG ADMIN ---

@app.route('/admin')
def admin_page():
    # Lấy TẤT CẢ nhân vật từ CSDL
    all_characters = NhanVat.query.all()
    # Gửi danh sách này tới file admin.html để hiển thị
    return render_template('admin.html', characters=all_characters)

@app.route('/add', methods=['POST'])
def add_character():
    # Lấy dữ liệu từ form được gửi lên
    ten = request.form.get('ten')
    do_hiem = int(request.form.get('do_hiem'))
    loai = request.form.get('loai')
    biet_danh = request.form.get('biet_danh')
    chuc_vu = request.form.get('chuc_vu')

    # Tạo một đối tượng NhanVat mới
    new_char = NhanVat(ten=ten, do_hiem=do_hiem, loai=loai, biet_danh=biet_danh, chuc_vu=chuc_vu)
    
    # Thêm vào CSDL và lưu lại
    db.session.add(new_char)
    db.session.commit()
    
    # Chuyển hướng người dùng về lại trang admin
    return redirect(url_for('admin_page'))

@app.route('/delete/<int:char_id>')
def delete_character(char_id):
    # Tìm nhân vật theo ID, nếu không thấy sẽ báo lỗi 404
    char_to_delete = NhanVat.query.get_or_404(char_id)
    
    # Xóa nhân vật khỏi CSDL và lưu lại
    db.session.delete(char_to_delete)
    db.session.commit()
    
    # Chuyển hướng về lại trang admin
    return redirect(url_for('admin_page'))
# --- CHẠY APP ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all() # Lệnh này sẽ tạo file database.db nếu chưa có
    app.run(debug=True)