from config.database import SessionLocal
from models import Student


def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()


def display_accepted_students():
    db = get_db()

    students = db.query(Student).filter(Student.accepted == True).limit(10).all()

    if not students:
        print("No accepted students found.")
        return

    total_students = len(students)
    print(f"\nDisplaying first {total_students} accepted student(s):\n")

    print(f"{'Name':<40} {'Reference':<20} {'Student Number':<20}")
    print("-" * 80)

    for student in students:
        print(f"{student.names:<40} {student.reference:<20} {student.std_no:<20}")


def main():
    display_accepted_students()


if __name__ == "__main__":
    main()
