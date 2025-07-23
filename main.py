from sqlalchemy.orm import joinedload

from config.database import SessionLocal
from models import Program, ProgramLevel, Student
from service import RegisterService


def register_students(level: ProgramLevel):
    db = SessionLocal()
    try:
        students = (
            db.query(Student)
            .join(Program)
            .options(joinedload(Student.student_info), joinedload(Student.program))
            .filter(
                Program.level == level,
                Student.std_no.is_(None),
                Student.accepted == True,
                Student.student_info != None,
            )
            .all()
        )

        if not students:
            print("No pending student registrations found.")
            return

        total_students = len(students)
        print(f"\nProcessing {total_students} pending student(s)...\n")

        for index, student in enumerate(students, 1):
            print(
                f"[{index}/{total_students}] Processing student: {student.student_info.name}"
            )
            try:
                program = student.program
                if not program:
                    print(
                        f"⚠️  Error: Program not found for student {student.student_info.name} (Reference: {student.reference})"
                    )
                    continue

                service = RegisterService(db, student, program)
                service.register_student()

            except Exception as e:
                print(f"❌ Failed to register {student.student_info.name}: {str(e)}\n")

    finally:
        db.close()


def main():
    register_students(ProgramLevel.diploma)


if __name__ == "__main__":
    main()
