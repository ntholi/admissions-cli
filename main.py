import time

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
            .options(
                joinedload(Student.student_info),
                joinedload(Student.program).joinedload(Program.faculty),
            )
            .filter(
                Program.level == level,
                Program.structure_id.in_([529, 530, 520, 504, 527]),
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
        print(f"\nProcessing {total_students} pending student(s) in chunks of 30...\n")

        chunk_size = 30
        total_chunks = (total_students + chunk_size - 1) // chunk_size

        for chunk_start in range(0, total_students, chunk_size):
            chunk_end = min(chunk_start + chunk_size, total_students)
            chunk_students = students[chunk_start:chunk_end]
            chunk_number = (chunk_start // chunk_size) + 1

            print(
                f"=== Processing Chunk {chunk_number} ({len(chunk_students)} students) ==="
            )

            registered_student_numbers = []

            for index, student in enumerate(chunk_students, 1):
                global_index = chunk_start + index
                print(
                    f"[{global_index}/{total_students}] Processing student: {student.student_info.name}"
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

                    db.refresh(student)
                    if student.std_no:
                        registered_student_numbers.append(str(student.std_no))

                except Exception as e:
                    print(
                        f"❌ Failed to register {student.student_info.name}: {str(e)}\n"
                    )

            if registered_student_numbers:
                print(f"\n🎓 Chunk {chunk_number} - Registered Student Numbers:")
                print(
                    "poetry run registry pull students ",
                    " ".join(registered_student_numbers),
                )
            else:
                print(
                    f"\n❌ Chunk {chunk_number} - No students were successfully registered"
                )

            print(f"=== Completed Chunk {chunk_number} ===\n")

            if chunk_number < total_chunks:
                print("⏳ Pausing for 1 minute before processing next chunk...")
                time.sleep(60)
                print("✅ Resuming processing...\n")

    finally:
        db.close()


def main():
    register_students(ProgramLevel.degree)


if __name__ == "__main__":
    main()
