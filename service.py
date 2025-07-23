import traceback

from rich import print
from sqlalchemy.orm import Session

from browser import Browser
from models import Program, Student


class RegisterService:

    def __init__(self, db: Session, student: Student, program: Program):
        self.db = db
        self.student = student
        self.program = program

    def clean_and_validate_name(
        self, surname: str, names: str
    ) -> tuple[str, str] | None:
        """Clean and validate a student name.

        Returns:
            tuple[str, str] | None: The cleaned (surname, names) if valid, None if invalid
        """
        if (
            not surname
            or not isinstance(surname, str)
            or not names
            or not isinstance(names, str)
        ):
            return None

        # Clean and validate surname
        surname_parts = surname.strip().split()
        if len(surname_parts) < 1:
            return None
        cleaned_surname = " ".join([part.strip().title() for part in surname_parts])

        # Clean and validate names
        names_parts = names.strip().split()
        if len(names_parts) < 1:
            return None
        cleaned_names = " ".join([part.strip().title() for part in names_parts])

        return (cleaned_surname, cleaned_names)

    def register_student(self):
        try:
            # Clean and validate the student name first
            cleaned_names = self.clean_and_validate_name(
                self.student.surname, self.student.names
            )
            if not cleaned_names:
                print(
                    f"❌ Invalid student name: {self.student.surname} {self.student.names}. Names must not be empty."
                )
                return

            # Update the student names with the cleaned version
            cleaned_surname, cleaned_names_part = cleaned_names
            self.student.surname = cleaned_surname
            self.student.names = cleaned_names_part

            browser = Browser(self.db)
            browser.check_logged_in()

            print(f"\nProcessing student registration...")
            std_no = browser.create_student(self.student)
            if not std_no:
                print("❌ Failed to create student record")
                return

            print(f"✅ Created student [{std_no}]")
            if not browser.add_student_details(std_no, self.student):
                print("❌ Failed to add student details")
                return

            print(f"✅ Added personal details")
            std_program_id = browser.register_program(std_no, self.program.code)
            if not std_program_id:
                print(f"✅ Failed to register program {self.program.code}")
                return

            print(f"✅ Registered program {self.program.code}")
            std_semester_id = browser.add_semester(std_program_id, self.program)
            if not std_semester_id:
                print("❌ Failed to add semester")
                return

            browser.add_modules(std_semester_id)
            browser.add_update(std_no)
            self.save_student_number(id=self.student.id, std_num=std_no)
            print(f"✅ Completed registration for student [{std_no}]")

        except Exception as e:
            print(f"❌ Registration failed: {str(e)}")
            traceback.print_exc()

    def save_student_number(self, id: str, std_num: str):
        student = self.db.query(Student).get(id)
        if student:
            student.std_no = std_num
            self.db.add(student)
            self.db.commit()
            print(f"✅ Saved student number {std_num} for student {id}\n")
        else:
            print(f"❌ Student with id {id} not found in database")
