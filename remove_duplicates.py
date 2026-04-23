#!/usr/bin/env python3
"""
Duplicate Data Remover for Clinic Management System
Removes duplicate patients and doctors from database
"""

import sqlite3
import pandas as pd

def check_duplicates():
    """Check for duplicate data in database"""
    print("🔍 Checking for duplicate data...")
    
    conn = sqlite3.connect('hospital.db')
    
    # Check duplicate patients
    patients_df = pd.read_sql_query("SELECT * FROM patient", conn)
    
    print(f"\n📊 Patients Analysis:")
    print(f"   Total records: {len(patients_df)}")
    
    # Check duplicates by name and contact
    patient_duplicates = patients_df[patients_df.duplicated(subset=['name', 'contact'], keep=False)]
    if not patient_duplicates.empty:
        print(f"   ⚠️  Found {len(patient_duplicates)} duplicate patient records")
        print("   Duplicate patients:")
        for _, row in patient_duplicates.iterrows():
            print(f"      - {row['name']} ({row['contact']}) - ID: {row['patient_id']}")
    else:
        print("   ✅ No duplicate patients found")
    
    # Check duplicate doctors
    doctors_df = pd.read_sql_query("SELECT * FROM doctor", conn)
    
    print(f"\n👨‍⚕️ Doctors Analysis:")
    print(f"   Total records: {len(doctors_df)}")
    
    # Check duplicates by name and contact
    doctor_duplicates = doctors_df[doctors_df.duplicated(subset=['name', 'contact'], keep=False)]
    if not doctor_duplicates.empty:
        print(f"   ⚠️  Found {len(doctor_duplicates)} duplicate doctor records")
        print("   Duplicate doctors:")
        for _, row in doctor_duplicates.iterrows():
            print(f"      - Dr. {row['name']} ({row['contact']}) - ID: {row['doctor_id']}")
    else:
        print("   ✅ No duplicate doctors found")
    
    conn.close()
    
    return len(patient_duplicates), len(doctor_duplicates)

def remove_duplicates():
    """Remove duplicate data from database"""
    print("\n🧹 Removing duplicate data...")
    
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Remove duplicate patients (keep first occurrence)
    cursor.execute('''
        DELETE FROM patient WHERE rowid NOT IN (
            SELECT MIN(rowid) FROM patient GROUP BY name, contact
        )
    ''')
    
    patients_removed = cursor.rowcount
    
    # Remove duplicate doctors (keep first occurrence)
    cursor.execute('''
        DELETE FROM doctor WHERE rowid NOT IN (
            SELECT MIN(rowid) FROM doctor GROUP BY name, contact
        )
    ''')
    
    doctors_removed = cursor.rowcount
    
    conn.commit()
    
    # Show results
    cursor.execute("SELECT COUNT(*) FROM patient")
    patient_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM doctor")
    doctor_count = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"\n📈 Results:")
    print(f"   Patients removed: {patients_removed}")
    print(f"   Doctors removed: {doctors_removed}")
    print(f"   Remaining patients: {patient_count}")
    print(f"   Remaining doctors: {doctor_count}")
    
    return patients_removed, doctors_removed

def clean_database_completely():
    """Clean database completely and reload fresh data"""
    print("\n🔄 Performing complete database cleanup...")
    
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Get counts before cleanup
    cursor.execute("SELECT COUNT(*) FROM patient")
    old_patients = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM doctor")
    old_doctors = cursor.fetchone()[0]
    
    # Clear all data
    cursor.execute("DELETE FROM patient")
    cursor.execute("DELETE FROM doctor")
    
    conn.commit()
    
    print(f"   Cleared {old_patients} patients and {old_doctors} doctors")
    
    conn.close()

def reload_fresh_data():
    """Reload fresh data from JSON files"""
    print("\n📥 Reloading fresh data...")
    
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Load patients
    try:
        with open('data/training_patients.json', 'r') as f:
            import json
            training_patients = json.load(f)
        
        with open('data/testing_patients.json', 'r') as f:
            testing_patients = json.load(f)
        
        all_patients = training_patients + testing_patients
        
        for patient in all_patients:
            cursor.execute('''
                INSERT INTO patient (patient_id, name, age, gender, contact)
                VALUES (?, ?, ?, ?, ?)
            ''', (patient['patient_id'], patient['name'], patient['age'], 
                  patient['gender'], patient['contact']))
        
        print(f"   ✅ Loaded {len(all_patients)} unique patients")
        
    except Exception as e:
        print(f"   ❌ Error loading patients: {e}")
    
    # Load doctors
    try:
        with open('data/training_doctors.json', 'r') as f:
            training_doctors = json.load(f)
        
        with open('data/testing_doctors.json', 'r') as f:
            testing_doctors = json.load(f)
        
        all_doctors = training_doctors + testing_doctors
        
        for doctor in all_doctors:
            cursor.execute('''
                INSERT INTO doctor (doctor_id, name, specialization, department, contact, experience)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (doctor['doctor_id'], doctor['name'], doctor['specialization'], 
                  doctor['department'], doctor['contact'], doctor['experience']))
        
        print(f"   ✅ Loaded {len(all_doctors)} unique doctors")
        
    except Exception as e:
        print(f"   ❌ Error loading doctors: {e}")
    
    conn.commit()
    
    # Final counts
    cursor.execute("SELECT COUNT(*) FROM patient")
    final_patients = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM doctor")
    final_doctors = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"\n🎉 Final Database Status:")
    print(f"   Patients: {final_patients}")
    print(f"   Doctors: {final_doctors}")

def main():
    """Main function"""
    print("🧹 Clinic Management System - Duplicate Data Remover")
    print("=" * 55)
    
    while True:
        print("\n" + "=" * 55)
        print("🔧 Duplicate Data Options:")
        print("1. Check for Duplicates")
        print("2. Remove Duplicates (Keep First)")
        print("3. Complete Database Cleanup & Reload")
        print("4. Show Current Database Status")
        print("0. Exit")
        print("=" * 55)
        
        choice = input("\nEnter your choice (0-4): ").strip()
        
        if choice == "0":
            print("👋 Goodbye!")
            break
        elif choice == "1":
            check_duplicates()
        elif choice == "2":
            remove_duplicates()
        elif choice == "3":
            clean_database_completely()
            reload_fresh_data()
        elif choice == "4":
            conn = sqlite3.connect('hospital.db')
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM patient")
            patient_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM doctor")
            doctor_count = cursor.fetchone()[0]
            
            print(f"\n📊 Current Database Status:")
            print(f"   Patients: {patient_count}")
            print(f"   Doctors: {doctor_count}")
            
            conn.close()
        else:
            print("❌ Invalid choice! Please try again.")

if __name__ == "__main__":
    main()
