import enum
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()


class ProgramLevel(enum.Enum):
    CERTIFICATE = "certificate"
    DIPLOMA = "diploma"
    DEGREE = "degree"


class Status(enum.Enum):
    ADMITTED = "Admitted"
    WAIT_LISTED = "Wait Listed"
    PRIVATE = "Private"
    DQ = "DQ"


class Sponsor(enum.Enum):
    HIGHER_LIFE = "Higher Life"
    OTHER = "Other"


class NextOfKinRelationship(enum.Enum):
    FATHER = "Father"
    MOTHER = "Mother"
    BROTHER = "Brother"
    SISTER = "Sister"
    SPOUSE = "Spouse"
    CHILD = "Child"
    OTHER = "Other"


class MaritalStatus(enum.Enum):
    SINGLE = "Single"
    MARRIED = "Married"
    DIVORCED = "Divorced"
    WIDOWED = "Widowed"
    OTHER = "Other"


class Gender(enum.Enum):
    MALE = "Male"
    FEMALE = "Female"


class Religion(enum.Enum):
    CHRISTIAN = "Christian"
    MUSLIM = "Muslim"
    HINDU = "Hindu"
    BUDDHIST = "Buddhist"
    OTHER = "Other"


class Faculty(Base):
    __tablename__ = "faculties"

    id = Column(Integer, primary_key=True)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    programs = relationship(
        "Program", back_populates="faculty", cascade="all, delete-orphan"
    )


class Program(Base):
    __tablename__ = "programs"

    id = Column(Integer, primary_key=True)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    level = Column(Enum(ProgramLevel), nullable=False)
    faculty_id = Column(
        Integer, ForeignKey("faculties.id", ondelete="CASCADE"), nullable=False
    )
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    faculty = relationship("Faculty", back_populates="programs")
    students = relationship(
        "Student", back_populates="program", cascade="all, delete-orphan"
    )


def generate_nanoid():
    return str(uuid.uuid4()).replace("-", "")[:21]


class Student(Base):
    __tablename__ = "students"

    id = Column(String, primary_key=True, default=generate_nanoid)
    no = Column(Integer, nullable=False, default=0)
    surname = Column(String, nullable=False, index=True)
    names = Column(String, nullable=False, index=True)
    candidate_no = Column(String, index=True)
    receipt_no = Column(String, index=True)
    sponsor = Column(Enum(Sponsor))
    phone_number = Column(String, nullable=False, index=True)
    status = Column(Enum(Status), nullable=False)
    accepted = Column(Boolean, nullable=False, default=False)
    reference = Column(String, index=True)
    program_id = Column(
        Integer, ForeignKey("programs.id", ondelete="CASCADE"), nullable=False
    )
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    program = relationship("Program", back_populates="students")
    student_info = relationship(
        "StudentInfo",
        back_populates="student",
        uselist=False,
        cascade="all, delete-orphan",
    )


class StudentInfo(Base):
    __tablename__ = "student_info"

    id = Column(String, primary_key=True, default=generate_nanoid)
    student_id = Column(
        String, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    std_no = Column(Integer)
    national_id = Column(String, nullable=False, index=True)
    reference = Column(String)
    name = Column(String, nullable=False, index=True)
    email = Column(String, nullable=False, unique=True, index=True)
    phone1 = Column(String, nullable=False)
    phone2 = Column(String)
    religion = Column(Enum(Religion), nullable=False)
    date_of_birth = Column(DateTime, nullable=False)
    gender = Column(Enum(Gender), nullable=False)
    marital_status = Column(Enum(MaritalStatus), nullable=False)
    birth_place = Column(String, nullable=False)
    home_town = Column(String, nullable=False)
    high_school = Column(String, nullable=False)
    next_of_kin_name = Column(String, nullable=False)
    next_of_kin_phone = Column(String, nullable=False)
    next_of_kin_relationship = Column(Enum(NextOfKinRelationship), nullable=False)
    paid = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    student = relationship("Student", back_populates="student_info")
