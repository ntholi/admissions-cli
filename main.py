from config.database import SessionLocal
from models import Program, ProgramLevel, Student, StudentInfo
from service import RegisterService


def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()


def get_students(level: ProgramLevel):
    db = get_db()
    return (
        db.query(Student)
        .join(Program)
        .filter(
            Program.level == level,
            Student.std_no.is_(None),
            Student.accepted == True,
            Student.student_info != None,
        )
        .limit(1)
        .all()
    )


def register_students(level: ProgramLevel):
    db = get_db()
    students = get_students(level)

    if not students:
        print("No pending student registrations found.")
        return

    total_students = len(students)
    print(f"\nProcessing {total_students} pending student(s)...\n")

    for index, student in enumerate(students, 1):
        print(
            f"[{index}/{total_students}] Processing student: {student.surname} {student.names}"
        )
        try:
            program = student.program
            if not program:
                print(
                    f"⚠️  Error: Program not found for student {student.surname} {student.names} (Reference: {student.reference})"
                )
                continue

            service = RegisterService(db, student, program)
            service.register_student()

        except Exception as e:
            print(
                f"❌ Failed to register {student.surname} {student.names}: {str(e)}\n"
            )


def main():
    register_students(ProgramLevel.diploma)


if __name__ == "__main__":
    main()
