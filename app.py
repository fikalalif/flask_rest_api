from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

# Inisialisasi aplikasi Flask
app = Flask(__name__)

# --- 1. Konfigurasi Koneksi Database ---
# Format URI: mysql+pymysql://<user>:<password>@<host>/<nama_database>
# Ganti 'root', 'password', dan 'buku_db' sesuai dengan konfigurasi database Anda.
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/buku_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inisialisasi objek SQLAlchemy
db = SQLAlchemy(app)


# --- 2. Mendefinisikan Model ---
# Model ini akan menjadi tabel 'book' di database
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    author = db.Column(db.String(100), nullable=False)

    # Fungsi untuk mengubah objek Book menjadi dictionary agar mudah di-serialize ke JSON
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author
        }

# --- 3. Implementasi CRUD ke Database ---

@app.route('/')
def home():
    return "Selamat datang di Book API dengan Database! Server berjalan."

# READ: Mendapatkan semua buku (GET)
@app.route('/books', methods=['GET'])
def get_all_books():
    books = Book.query.all()
    # Ubah setiap objek buku menjadi dictionary, lalu kirim sebagai JSON
    return jsonify([book.to_dict() for book in books])

# READ: Mendapatkan satu buku berdasarkan ID (GET)
@app.route('/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    # .get_or_404 akan otomatis mengembalikan error 404 jika ID tidak ditemukan
    book = Book.query.get_or_404(book_id)
    return jsonify(book.to_dict())

# CREATE: Menambahkan buku baru (POST)
@app.route('/books', methods=['POST'])
def add_book():
    if not request.is_json:
        return jsonify({"error": "Request harus dalam format JSON"}), 400
        
    data = request.get_json()
    if 'title' not in data or 'author' not in data:
        return jsonify({"error": "Input tidak lengkap, 'title' dan 'author' dibutuhkan"}), 400

    # Buat objek Book baru
    new_book = Book(title=data['title'], author=data['author'])

    # Tambahkan ke sesi database dan simpan (commit)
    db.session.add(new_book)
    db.session.commit()
    
    return jsonify(new_book.to_dict()), 201

# UPDATE: Memperbarui data buku (PUT)
@app.route('/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    book = Book.query.get_or_404(book_id)
    
    if not request.is_json:
        return jsonify({"error": "Request harus dalam format JSON"}), 400

    data = request.get_json()
    
    # Update data dari request
    book.title = data.get('title', book.title)
    book.author = data.get('author', book.author)
    
    db.session.commit()
    
    return jsonify(book.to_dict())

# DELETE: Menghapus buku (DELETE)
@app.route('/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    
    db.session.delete(book)
    db.session.commit()
    
    return jsonify({'message': f'Buku dengan ID {book_id} berhasil dihapus'})

# ... (ini adalah akhir dari kode class Book dan fungsi-fungsi CRUD Anda) ...
# ... (contohnya fungsi delete_book)

# vvv TAMBAHKAN KODE DI BAWAH INI vvv
# ==========================================================
# Perintah untuk membuat semua tabel yang didefinisikan dalam model
# Ini akan dijalankan sekali saat aplikasi dimulai
with app.app_context():
    db.create_all()
# ==========================================================


# Menjalankan aplikasi
if __name__ == '__main__':
    app.run(debug=True)