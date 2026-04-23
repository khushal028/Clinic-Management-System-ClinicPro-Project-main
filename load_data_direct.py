#!/usr/bin/env python3
"""
Direct Data Loader for Clinic Management System
Loads training and testing data directly into SQLite database
"""

import sqlite3
import json
import os
from datetime import datetime

def load_patients_directly():
    """Load patients directly from JSON files to database"""
    print("🏥 Loading Patients Directly...")
    
    # Connect to database
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Load training patients
    try:
        with open('data/training_patients.json', 'r') as f:
            training_patients = json.load(f)
            
        print(f"📊 Found {len(training_patients)} training patients")
        
        for patient in training_patients:
            cursor.execute('''
                INSERT OR IGNORE INTO patient (patient_id, name, age, gender, contact)
                VALUES (?, ?, ?, ?, ?)
            ''', (patient['patient_id'], patient['name'], patient['age'], 
                  patient['gender'], patient['contact']))
        
        print(f"✅ Training patients loaded")
        
    except FileNotFoundError:
        print("❌ training_patients.json not found")
    
    # Load testing patients
    try:
        with open('data/testing_patients.json', 'r') as f:
            testing_patients = json.load(f)
            
        print(f"📊 Found {len(testing_patients)} testing patients")
        
        for patient in testing_patients:
            cursor.execute('''
                INSERT OR IGNORE INTO patient (patient_id, name, age, gender, contact)
                VALUES (?, ?, ?, ?, ?)
            ''', (patient['patient_id'], patient['name'], patient['age'], 
                  patient['gender'], patient['contact']))
        
        print(f"✅ Testing patients loaded")
        
    except FileNotFoundError:
        print("❌ testing_patients.json not found")
    
    conn.commit()
    
    # Check results
    cursor.execute("SELECT COUNT(*) FROM patient")
    patient_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT name, age, gender FROM patient LIMIT 5")
    sample_patients = cursor.fetchall()
    
    conn.close()
    
    print(f"\n📈 Results:")
    print(f"   Total Patients in Database: {patient_count}")
    print(f"   Sample Patients:")
    for i, (name, age, gender) in enumerate(sample_patients, 1):
        print(f"   {i}. {name} (Age: {age}, Gender: {gender})")
    
    return patient_count

def load_doctors_directly():
    """Load doctors directly from JSON files to database"""
    print("\n👨‍⚕️ Loading Doctors Directly...")
    
    # Connect to database
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Load training doctors
    try:
        with open('data/training_doctors.json', 'r') as f:
            training_doctors = json.load(f)
            
        print(f"📊 Found {len(training_doctors)} training doctors")
        
        for doctor in training_doctors:
            cursor.execute('''
                INSERT OR IGNORE INTO doctor (doctor_id, name, specialization, department, contact, experience)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (doctor['doctor_id'], doctor['name'], doctor['specialization'], 
                  doctor['department'], doctor['contact'], doctor['experience']))
        
        print(f"✅ Training doctors loaded")
        
    except FileNotFoundError:
        print("❌ training_doctors.json not found")
    
    # Load testing doctors
    try:
        with open('data/testing_doctors.json', 'r') as f:
            testing_doctors = json.load(f)
            
        print(f"📊 Found {len(testing_doctors)} testing doctors")
        
        for doctor in testing_doctors:
            cursor.execute('''
                INSERT OR IGNORE INTO doctor (doctor_id, name, specialization, department, contact, experience)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (doctor['doctor_id'], doctor['name'], doctor['specialization'], 
                  doctor['department'], doctor['contact'], doctor['experience']))
        
        print(f"✅ Testing doctors loaded")
        
    except FileNotFoundError:
        print("❌ testing_doctors.json not found")
    
    conn.commit()
    
    # Check results
    cursor.execute("SELECT COUNT(*) FROM doctor")
    doctor_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT name, specialization, department FROM doctor LIMIT 5")
    sample_doctors = cursor.fetchall()
    
    conn.close()
    
    print(f"\n📈 Results:")
    print(f"   Total Doctors in Database: {doctor_count}")
    print(f"   Sample Doctors:")
    for i, (name, specialization, department) in enumerate(sample_doctors, 1):
        print(f"   {i}. Dr. {name} ({specialization}, {department})")
    
    return doctor_count

def show_database_status():
    """Show current database status"""
    print("\n📊 Database Status:")
    
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Patient stats
    cursor.execute("SELECT COUNT(*) FROM patient")
    patient_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM doctor")
    doctor_count = cursor.fetchone()[0]
    
    if patient_count > 0:
        cursor.execute("SELECT AVG(age), MIN(age), MAX(age) FROM patient")
        age_stats = cursor.fetchone()
        print(f"   Patients: {patient_count}")
        print(f"   Age Stats: Avg={age_stats[0]:.1f}, Min={age_stats[1]}, Max={age_stats[2]}")
        
        cursor.execute("SELECT gender, COUNT(*) FROM patient GROUP BY gender")
        gender_dist = cursor.fetchall()
        print(f"   Gender Distribution: {dict(gender_dist)}")
    
    if doctor_count > 0:
        cursor.execute("SELECT department, COUNT(*) FROM doctor GROUP BY department")
        dept_dist = cursor.fetchall()
        print(f"   Doctors: {doctor_count}")
        print(f"   Department Distribution: {dict(dept_dist)}")
    
    conn.close()

def main():
    """Main function"""
    print("🏥 Clinic Management System - Direct Data Loader")
    print("=" * 50)
    
    # Load data
    patient_count = load_patients_directly()
    doctor_count = load_doctors_directly()
    
    # Show status
    show_database_status()
    
    print(f"\n🎉 Success! Database is now ready:")
    print(f"   Patients: {patient_count}")
    print(f"   Doctors: {doctor_count}")
    print(f"\n📝 Now you can run: python train.py")
    print(f"🌐 And access: http://127.0.0.1:5000")

if __name__ == "__main__":
    main()
