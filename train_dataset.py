#!/usr/bin/env python3
"""
Training Dataset Loader for Clinic Management System
This script loads training and testing datasets into the database.
"""

import requests
import json
import os

# Base URL for the Flask application
BASE_URL = "http://127.0.0.1:5000"

def load_dataset(dataset_type, data_type):
    """Load dataset into database via API"""
    url = f"{BASE_URL}/api/load-{dataset_type}-data"
    payload = {"data_type": data_type}
    
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ {result['message']}")
            return True
        else:
            print(f"❌ Error loading {dataset_type} {data_type}: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to Flask server at {BASE_URL}")
        print("Please make sure the Flask app is running: python app.py")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def view_dataset(dataset_type, data_type):
    """View dataset contents via API"""
    url = f"{BASE_URL}/api/dataset/{dataset_type}/{data_type}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            print(f"\n📋 {dataset_type.capitalize()} {data_type.capitalize()} Dataset:")
            print(f"Total records: {len(data)}")
            
            for i, record in enumerate(data, 1):
                print(f"\n{i}. {record.get('name', 'N/A')}")
                for key, value in record.items():
                    if key != 'name':
                        print(f"   {key}: {value}")
            return True
        else:
            print(f"❌ Error viewing {dataset_type} {data_type}: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to Flask server at {BASE_URL}")
        print("Please make sure the Flask app is running: python app.py")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def check_server_status():
    """Check if Flask server is running"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        return response.status_code == 200
    except:
        return False

def main():
    """Main function to run dataset operations"""
    print("🏥 Clinic Management System - Dataset Loader")
    print("=" * 50)
    
    # Check if server is running
    if not check_server_status():
        print("❌ Flask server is not running!")
        print("Please start the server first: python app.py")
        return
    
    print("✅ Flask server is running!")
    
    while True:
        print("\n" + "=" * 50)
        print("📊 Dataset Management Options:")
        print("1. View Training Patients")
        print("2. View Training Doctors")
        print("3. View Testing Patients")
        print("4. View Testing Doctors")
        print("5. Load Training Patients to Database")
        print("6. Load Training Doctors to Database")
        print("7. Load Testing Patients to Database")
        print("8. Load Testing Doctors to Database")
        print("9. Load All Training Data")
        print("10. Load All Testing Data")
        print("11. Load All Data (Training + Testing)")
        print("0. Exit")
        print("=" * 50)
        
        choice = input("\nEnter your choice (0-11): ").strip()
        
        if choice == "0":
            print("👋 Goodbye!")
            break
        elif choice == "1":
            view_dataset("training", "patients")
        elif choice == "2":
            view_dataset("training", "doctors")
        elif choice == "3":
            view_dataset("testing", "patients")
        elif choice == "4":
            view_dataset("testing", "doctors")
        elif choice == "5":
            load_dataset("training", "patients")
        elif choice == "6":
            load_dataset("training", "doctors")
        elif choice == "7":
            load_dataset("testing", "patients")
        elif choice == "8":
            load_dataset("testing", "doctors")
        elif choice == "9":
            print("\n📥 Loading all training data...")
            load_dataset("training", "patients")
            load_dataset("training", "doctors")
        elif choice == "10":
            print("\n📥 Loading all testing data...")
            load_dataset("testing", "patients")
            load_dataset("testing", "doctors")
        elif choice == "11":
            print("\n📥 Loading all data...")
            load_dataset("training", "patients")
            load_dataset("training", "doctors")
            load_dataset("testing", "patients")
            load_dataset("testing", "doctors")
        else:
            print("❌ Invalid choice! Please try again.")

if __name__ == "__main__":
    main()
