import csv

from sqlalchemy import func

from config.database import SessionLocal
from models import Base, Student
from program_data import program_from_reference
from service import RegisterService


def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()


def register_students():
    db = get_db()
    students = (
        db.query(Student).filter(Student.paid == True, Student.std_no.is_(None)).all()
    )

    if not students:
        print("No pending student registrations found.")
        return

    total_students = len(students)
    print(f"\nProcessing {total_students} pending student(s)...\n")

    for index, student in enumerate(students, 1):
        print(f"[{index}/{total_students}] Processing student: {student.name}")
        try:
            program = program_from_reference(student.reference)
            if not program:
                print(
                    f"⚠️  Error: Program not found for student {student.name} (Reference: {student.reference})"
                )
                continue

            service = RegisterService(db, student, program)
            service.register_student()

        except Exception as e:
            print(f"❌ Failed to register {student.name}: {str(e)}\n")


def display_students():
    db = get_db()

    students = (
        db.query(Student)
        .filter(Student.paid == True, Student.std_no.isnot(None))
        .order_by(Student.std_no.asc())
        .all()
    )
    total_students = len(students)
    print(f"\nDisplaying {total_students} registered student(s):\n")

    print(f"{'Student Number':<40} {'Name':<40} {'Program':<40}")
    print("-" * 90)
    for student in students:
        program = program_from_reference(student.reference)
        program_code = program.code if program else "Unknown"
        print(f"{student.std_no:<40} {student.name:<40} {program_code:<40}")


def export_students_by_program():
    db = get_db()

    students = (
        db.query(Student).filter(Student.paid == True, Student.std_no.isnot(None)).all()
    )
    if not students:
        print("No registered students found.")
        return

    students_data = []
    for student in students:
        program = program_from_reference(student.reference)
        program_code = program.code if program else "Unknown"
        students_data.append(
            {
                "std_no": student.std_no,
                "name": student.name,
                "program": program_code,
                "program_sort": program_code,  # Used for sorting
            }
        )

    students_data.sort(key=lambda x: x["program_sort"])
    total_students = len(students_data)

    print(f"\nExporting {total_students} registered student(s) ordered by program:\n")

    print(f"{'Student Number':<20} {'Name':<40} {'Program':<20}")
    print("-" * 80)

    for student in students_data:
        print(f"{student['std_no']:<20} {student['name']:<40} {student['program']:<20}")

    filename = "students_by_program.csv"
    with open(filename, "w", newline="") as csvfile:
        fieldnames = ["Student Number", "Name", "Program"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for student in students_data:
            writer.writerow(
                {
                    "Student Number": student["std_no"],
                    "Name": student["name"],
                    "Program": student["program"],
                }
            )

    print(f"\nData exported to {filename}")


def main():
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "--export":
            export_students_by_program()
        elif sys.argv[1] == "--display":
            display_students()
        else:
            print("Unknown command. Available commands: --export, --display")
    else:
        register_students()


if __name__ == "__main__":
    main()
