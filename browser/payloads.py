import datetime

from sqlalchemy.orm import Session

from constants import CURRENT_TERM, INTAKE_DATE
from models import Program, Student


def format_date(date):
    date_format = "%Y-%m-%d"
    return datetime.datetime.fromtimestamp(date).strftime(date_format)


def create_student_payload(student: Student) -> dict:
    program = student.program
    if not program:
        raise ValueError(
            "Program not found for student: ",
            student.student_info.name if student.student_info else "Unknown",
        )

    faculty = program.faculty
    if not faculty:
        raise ValueError(
            "Faculty not found for program: ",
            program.name if program else "Unknown",
        )

    student_info = student.student_info
    if not student_info:
        raise ValueError("Student info not found for student")

    return {
        "x_InstitutionID": "1",
        "x_OthChgID": "OthChg0502",
        "x_IntakeDateCode": INTAKE_DATE,
        "x_StudentName": student_info.name,
        "x_StudentNo": student_info.national_id,
        "x_StudentStatus": "Active",
        "x_opSchoolID": faculty.id,
        "x_opProgramID": 137 if program.id == -1 else program.id,
        "x_opTermCode": CURRENT_TERM,
        "x_CountryCode": "LSO",
        "x_StdContactNo": student_info.phone1,
        "x_StdContactNo2": student_info.phone2 if student_info.phone2 else "",
        "x_StdEmail": student_info.email,
        "btnAction": "Add",
    }


def student_details_payload(std_no: str, std: Student) -> dict:
    student_info = std.student_info
    if not student_info:
        raise ValueError("Student info not found for student")

    if student_info.gender.value.upper() == "MALE":
        gender = "M"
    elif student_info.gender.value.upper() == "FEMALE":
        gender = "F"
    else:
        gender = "U"

    if student_info.marital_status.value.upper() == "SINGLE":
        marital_status = "S"
    elif student_info.marital_status.value.upper() == "MARRIED":
        marital_status = "M"
    else:
        marital_status = "U"

    return {
        "x_DateApplied": today(),
        "x_BirthDate": format_date(student_info.date_of_birth),
        "x_OfferTypeCode": "Full Acceptance",
        "x_ReligionCode": student_info.religion.value,
        "x_RaceCode": "African",
        "x_Nationality": "LSO",
        "x_Sex": gender,
        "x_MaritalStatus": marital_status,
        "x_CampusCode": "Lesotho",
        "x_StudentID": std_no,
        "x_EmergencyRelation": student_info.next_of_kin_relationship.value,
        "x_EmergencyContact": student_info.next_of_kin_name,
        "x_EmergencyNo": student_info.next_of_kin_phone,
        "btnAction": "Add",
    }


def register_program_payload(std_no: str, program_code: str, db: Session) -> dict:
    program = db.query(Program).filter(Program.code == program_code).first()
    if not program or not program.structure_id:
        raise ValueError(
            "Program with code not found, or missing structure id, code: ",
            program_code,
        )
    return {
        "a_add": "A",
        "x_StudentID": std_no,
        "x_StdProgRegDate": today(),
        "x_ProgramID": 137 if program.id == -1 else program.id,
        "x_ProgramIntakeDate": INTAKE_DATE,
        "x_TermCode": CURRENT_TERM,
        "x_StructureID": program.structure_id,
        "x_ProgStreamCode": "Normal",
        "x_ProgramStatus": "Active",
        "btnAction": "Add",
    }


def add_semester_payload(
    std_program_id: int, program_code: str, term: str, semester_id: str, db: Session
) -> dict:
    program = db.query(Program).filter(Program.code == program_code).first()

    if not program or not program.structure_id:
        raise ValueError(
            "Program with code not found, or missing structure id, code: ", program_code
        )

    faculty = program.faculty
    if not faculty:
        raise ValueError(
            "Faculty not found for program: ",
            program.name if program else "Unknown",
        )

    return {
        "x_StdProgramID": std_program_id,
        "x_SchoolID": faculty.id,
        "x_ProgramID": 137 if program.id == -1 else program.id,
        "x_TermCode": term,
        "x_StructureID": program.structure_id,
        "x_SemesterID": semester_id,
        "x_CampusCode": "Lesotho",
        "x_StdSemCAFDate": today(),
        "x_SemesterStatus": "Active",
        "btnAction": "Add",
    }


def add_update_payload(std_no: str) -> dict:
    return {
        "a_add": "A",
        "x_StudentID": std_no,
        "x_SuppObjectCode": "REG_SEMESTER",
        "btnAction": "Add",
    }


def today() -> str:
    return datetime.date.today().strftime("%Y-%m-%d")
