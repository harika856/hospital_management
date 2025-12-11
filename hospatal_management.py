import csv
import json
import os
from datetime import datetime

patients = {}  # patient_id --->{"name", "diagnosis", "medications"}
appointments = []  # list of tuples (date, time, doctor, patient_id)
patients_csv_file = "patients.csv"
audit_log_file = "audit.log"
backup_file = "patients_backup.json"


def log_action(action):# this is used for get cureent time
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(audit_log_file, "a") as f:
        f.write(f"[{timestamp}] {action}\n")


def load_patients():# this is used for to load info
    if not os.path.exists(patients_csv_file):
        return
    with open(patients_csv_file, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = row['patient_id']
            patients[pid] = {
                "name": row['name'],
                "diagnosis": row['diagnosis'],
                "medications": row['medications'].split(';') if row['medications'] else []
            }


def save_patients_to_csv():# this function used to save patients ifo to store in csv
    with open(patients_csv_file, 'w', newline='') as f:
        fieldnames = ['patient_id', 'name', 'diagnosis', 'medications']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for pid, data in patients.items():
            writer.writerow({
                'patient_id': pid,
                'name': data['name'],
                'diagnosis': data['diagnosis'],
                'medications': ';'.join(data['medications'])
            })


def backup_to_json():#this is used to store backup for json
    try:
        with open(backup_file, 'w') as f:
            json.dump(patients, f, indent=4)
        log_action("backup successful.")
        print("backup completed successfully.")
    except Exception as e:
        log_action(f"backup failed: {e}")
        print("backup failed!")


def add_patient(): #this is used to add patient info
    pid = input("enter patient id: ").strip()
    if pid in patients:
        print("Patient ID already exists no need to write again")
        return
    name = input("enter name: ").strip()
    diagnosis = input("enter diagnosis: ").strip()
    meds_input = input("enter medications (comma-separated): ").strip()
    medications = [m.strip() for m in meds_input.split(',')] if meds_input else []

    patients[pid] = {
        "name": name,
        "diagnosis": diagnosis,
        "medications": medications
    }
    save_patients_to_csv()
    log_action(f"added patient {pid}")
    print(f"patient {name} added successfully!")


def view_patients():#this is used to view patients information
    if not patients:
        print("no patients found!")
        return
    print("\n-----patient list-----")
    for pid, data in patients.items():
        print(
            f"ID: {pid}, name: {data['name']}, diagnosis: {data['diagnosis']}, medications: {', '.join(data['medications'])}")


def is_time_slot_free(date, time):#this function used to chek time slot is free or not
    for appt in appointments:
        if appt[0] == date and appt[1] == time:
            return False
    return True


def schedule_appointment():#this fuction is used for scedule appoitment
    pid = input("enter Patient ID: ").strip()
    if pid not in patients:
        print("invalid Patient ID!")
        return
    date = input("enter date (YYYY-MM-DD): ").strip()
    time = input("enter time (HH:MM): ").strip()
    doctor = input("enter doctor Name: ").strip()
    if not is_time_slot_free(date, time):
        print("time slot already booked!")
        return
    appointments.append((date, time, doctor, pid))
    log_action(f"scheduled appointment for {pid} on {date} at {time} with Dr. {doctor}")
    print("appointment scheduled successfully!")


def cancel_appointment():#this function is used for cancel appoitment
    pid = input("enter Patient ID: ").strip()
    date = input("enter Date (YYYY-MM-DD): ").strip()
    time = input("enter Time (HH:MM): ").strip()
    for appt in appointments:
        if appt[0] == date and appt[1] == time and appt[3] == pid:
            appointments.remove(appt)
            log_action(f"appointment canceled for {pid} on {date} at {time}")
            print("appointment canceled successfully!")
            return
    print("no matching appointment found!")


def view_appointments():#this function used for view all appointments information
    if not appointments:
        print("no appointments scheduled!")
        return
    print("\n--- appointments ---")
    for appt in appointments:
        pid = appt[3]
        print(f"Date: {appt[0]}, time: {appt[1]}, doctor: {appt[2]}, patient: {patients[pid]['name']} ({pid})")


def generate_treatment_report():#this is used for genarate report
    if not patients:
        print("No patient data!")
        return
    report = {}
    for pid, data in patients.items():
        diag = data['diagnosis']
        report.setdefault(diag, []).append(f"{data['name']} ({pid})")
    print("\n--- treatment report ---")
    for diag, plist in report.items():
        print(f"diagnosis: {diag}")
        for p in plist:
            print(f"  - {p}")

#main function  code execute starts from here user enter options what he want to do
def main_menu():
    load_patients()
    while True:
        print("\n--- hospital management Menu ---")
        print("1. add patient")
        print("2. view patients")
        print("3. schedule appointment")
        print("4. cancel appointment")
        print("5. view appointments")
        print("6. generate treatment Report")
        print("7. backup records")
        print("8. exit")
        choice = input("enter choice: ").strip()

        if choice == "1":
            add_patient()
        elif choice == "2":
            view_patients()
        elif choice == "3":
            schedule_appointment()
        elif choice == "4":
            cancel_appointment()
        elif choice == "5":
            view_appointments()
        elif choice == "6":
            generate_treatment_report()
        elif choice == "7":
            backup_to_json()
        elif choice == "8":
            save_patients_to_csv()
            print("exiting program...")
            break
        else:
            print("invalid choice! Please try again.")


if __name__ == "__main__":#calling main function here
    main_menu()
