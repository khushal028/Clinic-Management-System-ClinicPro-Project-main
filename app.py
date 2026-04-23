from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
import os
import json

app = Flask(__name__)
CORS(app)

# Database config
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'hospital.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------- MODELS ---------------- #

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.String(20), unique=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    contact = db.Column(db.String(20))

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name
        }

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.String(20), unique=True)
    name = db.Column(db.String(100))
    specialization = db.Column(db.String(100))
    department = db.Column(db.String(100))
    contact = db.Column(db.String(20))
    experience = db.Column(db.String(50))

    def to_dict(self):
        return {"id": self.id, "name": self.name}

# Create DB
with app.app_context():
    db.create_all()

def generate_id(prefix):
    return f"{prefix}{datetime.now().strftime('%Y%m%d%H%M%S')}"

# ---------------- TRAINING DATA LOADING FUNCTIONS ---------------- #

def load_dataset(dataset_type, data_type):
    try:
        file_path = os.path.join(basedir, 'data', f'{dataset_type}_{data_type}.json')
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def load_training_data(data_type):
    return load_dataset('training', data_type)

def load_testing_data(data_type):
    return load_dataset('testing', data_type)

# ---------------- TRAINING DATA API ENDPOINTS ---------------- #

@app.route('/api/dataset/<dataset_type>/<data_type>', methods=['GET'])
def get_dataset(dataset_type, data_type):
    if dataset_type not in ['training', 'testing'] or data_type not in ['patients', 'doctors']:
        return jsonify({"error": "Invalid dataset type or data type"}), 400
    
    data = load_dataset(dataset_type, data_type)
    return jsonify(data)

@app.route('/api/load-training-data', methods=['POST'])
def load_training_data_to_db():
    data_type = request.json.get('data_type')
    if data_type not in ['patients', 'doctors']:
        return jsonify({"error": "Invalid data type"}), 400
    
    dataset = load_training_data(data_type)
    
    if data_type == 'patients':
        for patient_data in dataset:
            existing = Patient.query.filter_by(patient_id=patient_data['patient_id']).first()
            if not existing:
                patient = Patient(**patient_data)
                db.session.add(patient)
    elif data_type == 'doctors':
        for doctor_data in dataset:
            existing = Doctor.query.filter_by(doctor_id=doctor_data['doctor_id']).first()
            if not existing:
                doctor = Doctor(**doctor_data)
                db.session.add(doctor)
    
    db.session.commit()
    return jsonify({"message": f"Loaded {len(dataset)} {data_type} into database"})

@app.route('/api/load-testing-data', methods=['POST'])
def load_testing_data_to_db():
    data_type = request.json.get('data_type')
    if data_type not in ['patients', 'doctors']:
        return jsonify({"error": "Invalid data type"}), 400
    
    dataset = load_testing_data(data_type)
    
    if data_type == 'patients':
        for patient_data in dataset:
            existing = Patient.query.filter_by(patient_id=patient_data['patient_id']).first()
            if not existing:
                patient = Patient(**patient_data)
                db.session.add(patient)
    elif data_type == 'doctors':
        for doctor_data in dataset:
            existing = Doctor.query.filter_by(doctor_id=doctor_data['doctor_id']).first()
            if not existing:
                doctor = Doctor(**doctor_data)
                db.session.add(doctor)
    
    db.session.commit()
    return jsonify({"message": f"Loaded {len(dataset)} {data_type} into database"})

# ---------------- STATIC ROUTES ---------------- #

@app.route('/')
def home():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_files(filename):
    return send_from_directory('.', filename)

# ---------------- LOGIN API (UPDATED) ---------------- #

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json

    role = data.get('role')

    # 🔥 ANY USER CAN LOGIN (NO CHECK)
    if role == "doctor":
        return jsonify({"success": True, "redirect": "Doctor_dashboard.html"})

    elif role == "assistant-doctor":
        return jsonify({"success": True, "redirect": "checkup.html"})

    elif role == "receptionist":
        return jsonify({"success": True, "redirect": "receptionist-dashboard-with-profile-and-checkup.html"})

    elif role == "admin":
        return jsonify({"success": True, "redirect": "admin.html"})

    elif role == "pharmacist":
        return jsonify({"success": True, "redirect": "Pharma.html"})

    elif role == "patient":
        return jsonify({"success": True, "redirect": "patient_page.html"})

    return jsonify({"success": False, "message": "Invalid role"})

# ---------------- PATIENT API ---------------- #

@app.route('/api/patients', methods=['GET', 'POST'])
def patients():
    if request.method == 'GET':
        return jsonify([p.to_dict() for p in Patient.query.all()])
    
    data = request.json
    p = Patient(
        patient_id=generate_id('P'),
        name=data['name'],
        age=data['age'],
        gender=data['gender'],
        contact=data['contact']
    )
    db.session.add(p)
    db.session.commit()
    return jsonify(p.to_dict())

# ---------------- DOCTOR API (ADDED) ---------------- #

@app.route('/api/doctors', methods=['GET', 'POST'])
def doctors():
    if request.method == 'GET':
        return jsonify([d.to_dict() for d in Doctor.query.all()])
    
    data = request.json
    d = Doctor(
        doctor_id=generate_id('D'),
        name=data['name'],
        specialization=data['specialization'],
        department=data['department'],
        contact=data['contact'],
        experience=data['experience']
    )
    db.session.add(d)
    db.session.commit()
    return jsonify(d.to_dict())

# ---------------- RUN ---------------- #

if __name__ == '__main__':
    app.run(debug=True)