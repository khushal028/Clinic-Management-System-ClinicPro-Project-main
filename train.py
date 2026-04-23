#!/usr/bin/env python3
"""
Training Module for Clinic Management System
This script handles data training, model training, and dataset management.
"""

import os
import json
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import pickle

class ClinicTrainer:
    def __init__(self, db_path="hospital.db"):
        self.db_path = db_path
        self.models_dir = "models"
        self.data_dir = "data"
        
        # Create directories if they don't exist
        os.makedirs(self.models_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
        
    def load_data_from_db(self):
        """Load patient and doctor data from SQLite database"""
        conn = sqlite3.connect(self.db_path)
        
        # Load patients
        patients_df = pd.read_sql_query("SELECT * FROM patient", conn)
        
        # Load doctors
        doctors_df = pd.read_sql_query("SELECT * FROM doctor", conn)
        
        conn.close()
        
        return patients_df, doctors_df
    
    def load_training_datasets(self):
        """Load training datasets from JSON files"""
        training_patients = []
        training_doctors = []
        
        try:
            with open(os.path.join(self.data_dir, 'training_patients.json'), 'r') as f:
                training_patients = json.load(f)
                
            with open(os.path.join(self.data_dir, 'training_doctors.json'), 'r') as f:
                training_doctors = json.load(f)
                
        except FileNotFoundError as e:
            print(f"Warning: {e}")
            
        return training_patients, training_doctors
    
    def prepare_features(self, patients_df, doctors_df):
        """Prepare features for machine learning"""
        features = []
        labels = []
        
        # Create patient-doctor matching features
        for _, patient in patients_df.iterrows():
            for _, doctor in doctors_df.iterrows():
                # Feature engineering
                feature_vector = [
                    patient['age'],
                    1 if patient['gender'] == 'Male' else 0,
                    len(doctor['specialization']),
                    hash(doctor['department']) % 100,
                    int(doctor['experience'].split()[0]) if doctor['experience'].split()[0].isdigit() else 10
                ]
                
                # Simple rule-based labeling (you can improve this)
                # Match based on department specialization
                label = self._assign_department(patient, doctor)
                
                features.append(feature_vector)
                labels.append(label)
        
        return np.array(features), np.array(labels)
    
    def _assign_department(self, patient, doctor):
        """Assign department based on simple rules"""
        # Simple heuristic for department assignment
        departments = ['Cardiology', 'Dermatology', 'Orthopedics', 'Pediatrics', 
                      'Neurology', 'ENT', 'OPD', 'Dental']
        
        # Use age and gender to assign departments (simplified logic)
        if patient['age'] > 50 and patient['gender'] == 'Male':
            return 'Cardiology'
        elif patient['age'] < 18:
            return 'Pediatrics'
        elif patient['age'] > 40:
            return 'Orthopedics'
        else:
            return departments[hash(str(patient['age']) + patient['gender']) % len(departments)]
    
    def train_department_assignment_model(self):
        """Train a model for department assignment"""
        print("🤖 Training Department Assignment Model...")
        
        # Load data
        patients_df, doctors_df = self.load_data_from_db()
        
        if patients_df.empty or doctors_df.empty:
            print("❌ No data found in database. Please load datasets first.")
            return None
        
        # Prepare features
        X, y = self.prepare_features(patients_df, doctors_df)
        
        # Encode labels
        label_encoder = LabelEncoder()
        y_encoded = label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42
        )
        
        # Train model
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"✅ Model trained with accuracy: {accuracy:.2f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=label_encoder.classes_))
        
        # Save model and encoder
        model_path = os.path.join(self.models_dir, 'department_model.pkl')
        encoder_path = os.path.join(self.models_dir, 'label_encoder.pkl')
        
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
            
        with open(encoder_path, 'wb') as f:
            pickle.dump(label_encoder, f)
        
        print(f"💾 Model saved to {model_path}")
        print(f"💾 Encoder saved to {encoder_path}")
        
        return model, label_encoder
    
    def predict_department(self, patient_data, doctor_data):
        """Predict department assignment for patient-doctor pair"""
        model_path = os.path.join(self.models_dir, 'department_model.pkl')
        encoder_path = os.path.join(self.models_dir, 'label_encoder.pkl')
        
        if not os.path.exists(model_path) or not os.path.exists(encoder_path):
            print("❌ Model not found. Please train the model first.")
            return None
        
        # Load model and encoder
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
            
        with open(encoder_path, 'rb') as f:
            label_encoder = pickle.load(f)
        
        # Prepare features
        features = np.array([[
            patient_data['age'],
            1 if patient_data['gender'] == 'Male' else 0,
            len(doctor_data['specialization']),
            hash(doctor_data['department']) % 100,
            int(doctor_data['experience'].split()[0]) if doctor_data['experience'].split()[0].isdigit() else 10
        ]])
        
        # Predict
        prediction = model.predict(features)[0]
        department = label_encoder.inverse_transform([prediction])[0]
        
        return department
    
    def generate_training_report(self):
        """Generate a comprehensive training report"""
        print("\n📊 Generating Training Report...")
        
        # Load data
        patients_df, doctors_df = self.load_data_from_db()
        training_patients, training_doctors = self.load_training_datasets()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "database_stats": {
                "total_patients": len(patients_df),
                "total_doctors": len(doctors_df)
            },
            "training_datasets": {
                "training_patients_count": len(training_patients),
                "training_doctors_count": len(training_doctors)
            },
            "patient_demographics": {
                "age_range": [int(patients_df['age'].min()), int(patients_df['age'].max())] if not patients_df.empty else [0, 0],
                "gender_distribution": patients_df['gender'].value_counts().to_dict() if not patients_df.empty else {}
            },
            "doctor_specializations": doctors_df['specialization'].value_counts().to_dict() if not doctors_df.empty else {}
        }
        
        # Save report
        report_path = os.path.join(self.data_dir, 'training_report.json')
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📋 Training report saved to {report_path}")
        
        # Display summary
        print("\n📈 Training Summary:")
        print(f"   Database Patients: {report['database_stats']['total_patients']}")
        print(f"   Database Doctors: {report['database_stats']['total_doctors']}")
        print(f"   Training Patients: {report['training_datasets']['training_patients_count']}")
        print(f"   Training Doctors: {report['training_datasets']['training_doctors_count']}")
        
        return report

def main():
    """Main training function"""
    print("🏥 Clinic Management System - Training Module")
    print("=" * 50)
    
    trainer = ClinicTrainer()
    
    while True:
        print("\n" + "=" * 50)
        print("🤖 Training Options:")
        print("1. Train Department Assignment Model")
        print("2. Load Data from Database")
        print("3. Generate Training Report")
        print("4. Predict Department (Demo)")
        print("5. View Training Statistics")
        print("0. Exit")
        print("=" * 50)
        
        choice = input("\nEnter your choice (0-5): ").strip()
        
        if choice == "0":
            print("👋 Goodbye!")
            break
        elif choice == "1":
            trainer.train_department_assignment_model()
        elif choice == "2":
            patients_df, doctors_df = trainer.load_data_from_db()
            print(f"\n📊 Loaded {len(patients_df)} patients and {len(doctors_df)} doctors")
        elif choice == "3":
            trainer.generate_training_report()
        elif choice == "4":
            # Demo prediction
            patients_df, doctors_df = trainer.load_data_from_db()
            if not patients_df.empty and not doctors_df.empty:
                patient = patients_df.iloc[0].to_dict()
                doctor = doctors_df.iloc[0].to_dict()
                
                department = trainer.predict_department(patient, doctor)
                if department:
                    print(f"\n🔮 Predicted department: {department}")
                    print(f"   Patient: {patient['name']} (Age: {patient['age']})")
                    print(f"   Doctor: {doctor['name']} ({doctor['specialization']})")
        elif choice == "5":
            patients_df, doctors_df = trainer.load_data_from_db()
            print(f"\n📈 Database Statistics:")
            print(f"   Total Patients: {len(patients_df)}")
            print(f"   Total Doctors: {len(doctors_df)}")
            
            if not patients_df.empty:
                print(f"   Patient Age Range: {patients_df['age'].min()} - {patients_df['age'].max()}")
                print(f"   Gender Distribution: {patients_df['gender'].value_counts().to_dict()}")
            
            if not doctors_df.empty:
                print(f"   Specializations: {list(doctors_df['specialization'].unique())}")
        else:
            print("❌ Invalid choice! Please try again.")

if __name__ == "__main__":
    main()
