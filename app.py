from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)
CORS(app)

# MODEL / TABEL

class User(db.Model):
    __tablename__ = 'users'

    id      = db.Column(db.Integer, primary_key=True)
    name    = db.Column(db.String(100), nullable=False)
    email   = db.Column(db.String(100), unique=True, nullable=False)
    age     = db.Column(db.Integer)

    def to_dict(self):
        return {
            "id"    : self.id,
            "name"  : self.name,
            "email" : self.email,
            "age"   : self.age
        }
    
def reset_auto_increment():
    db.session.execute(db.text("ALTER TABLE users AUTO_INCREMENT = 1"))
    db.session.commit()
    
def reorder_id():
    users = User.query.order_by(User.id).all()
    for index, user in enumerate(users, start = 1):
        user.id = index
    db.session.commit()
    reset_auto_increment()

# ENDPOINT

# GET ALL
@app.route('/users', methods=['GET'])
def get_all():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users]), 200

# GET BY ID
@app.route('/users/<int:id>', methods=['GET'])
def get_by_id(id):
    user = User.query.get(id)
    if not user:
        return jsonify({"message": "User tidak ditemukan"}), 404
    return jsonify(user.to_dict()), 200

# POST
@app.route('/users', methods=['POST'])
def create():
    data = request.get_json()
    user = User(
        name    = data['name'],
        email   = data['email'],
        age     = data.get('age')
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "Berhasil ditambahkan", "data": user.to_dict()}), 201

# PUT BY ID
@app.route('/users/<int:id>', methods=['PUT'])
def update(id):
    user = User.query.get(id)
    if not user:
        return jsonify({"message": "User tidak ditemukan"}), 404

    data        = request.get_json()
    user.name   = data.get('name', user.name)
    user.email  = data.get('email', user.email)
    user.age    = data.get('age', user.age)

    db.session.commit()
    return jsonify({"message": "Berhasil diupdate", "data": user.to_dict()}), 200

# DELETE BY ID
@app.route('/users/<int:id>', methods=['DELETE'])
def delete(id):
    user = User.query.get(id)
    if not user:
        return jsonify({"message": "User tidak ditemukan"}), 404

    db.session.delete(user)
    db.session.commit()
    
    reorder_id()
    
    return jsonify({"message": "Berhasil dihapus"}), 200

# JALANKAN

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)