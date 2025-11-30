from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
import json

app = Flask(__name__)
app.secret_key = "dev-secret"

DATA_USERS = "users.json"
DATA_SOLDIERS = "thongtin.json"

# -----------------------------
# Load/Save users
# -----------------------------
def load_users():
    if not os.path.exists(DATA_USERS):
        return []
    with open(DATA_USERS, "r", encoding="utf-8") as f:
        return json.load(f)

def save_users(users):
    with open(DATA_USERS, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4, ensure_ascii=False)

# -----------------------------
# Load/Save soldiers
# -----------------------------
def load_soldiers():
    if not os.path.exists(DATA_SOLDIERS):
        return []
    with open(DATA_SOLDIERS, "r", encoding="utf-8") as f:
        return json.load(f)

def save_soldiers(data):
    with open(DATA_SOLDIERS, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# -----------------------------
# Trang đăng ký
# -----------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get("username").strip()
        password = request.form.get("password").strip()
        users = load_users()
        for user in users:
            if user["username"] == username:
                flash("Tên đăng nhập đã tồn tại!")
                return redirect(url_for("register"))
        users.append({"username": username, "password": password})
        save_users(users)
        flash("Đăng ký thành công! Hãy đăng nhập.")
        return redirect(url_for("login"))
    return render_template("register.html")

# -----------------------------
# Trang đăng nhập
# -----------------------------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get("username").strip()
        password = request.form.get("password").strip()
        users = load_users()
        for user in users:
            if user["username"] == username and user["password"] == password:
                session['username'] = username
                return redirect(url_for("home_page"))
        flash("Sai tài khoản hoặc mật khẩu!")
        return redirect(url_for("login"))
    return render_template("login.html")

# -----------------------------
# Trang home
# -----------------------------
@app.route('/home', methods=['GET', 'POST'])
def home_page():
    username = session.get('username')
    if not username:
        flash("Vui lòng đăng nhập trước!")
        return redirect(url_for("login"))

    soldiers = load_soldiers()
    matched_soldiers = []
    duplicate_found = False

    if request.method == 'POST':
        hoten = request.form['hoten']
        ngaysinh = request.form['ngaysinh']
        quequan = request.form['quequan']
        ngayhisin = request.form['ngayhisin']
        lienhe = request.form['lienhe']
        role = request.form['role']
        hinh = request.files.get('hinh')
        hinh_filename = None

        if hinh and hinh.filename != "":
            folder = "static/uploads"
            os.makedirs(folder, exist_ok=True)
            hinh_filename = os.path.join(folder, hinh.filename)
            hinh.save(hinh_filename)

        new_soldier = {
            "hoten": hoten,
            "ngaysinh": ngaysinh,
            "quequan": quequan,
            "ngayhisin": ngayhisin,
            "lienhe": lienhe,
            "role": role,
            "hinh": hinh_filename
        }

        # Kiểm tra trùng thông tin (trùng 4/6 trường: hoten, ngaysinh, quequan, ngayhisin)
        for s in soldiers:
            match_count = 0
            if s["hoten"] == hoten: match_count += 1
            if s["ngaysinh"] == ngaysinh: match_count += 1
            if s["quequan"] == quequan: match_count += 1
            if s["ngayhisin"] == ngayhisin: match_count += 1
            if match_count >= 4:
                duplicate_found = True
                matched_soldiers.append(s)

        # Lưu thông tin mới
        soldiers.append(new_soldier)
        save_soldiers(soldiers)

    return render_template("home.html",
                           name=username,
                           soldiers=soldiers,
                           duplicate_found=duplicate_found,
                           matched_soldiers=matched_soldiers)

# -----------------------------
# Đăng xuất
# -----------------------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    flash("Bạn đã đăng xuất.")
    return redirect(url_for("login"))

# -----------------------------
# Chạy website
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
