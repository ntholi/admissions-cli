import enum
import uuid
from datetime import datetime
from typing import Optional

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
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func

Base = declarative_base()


class ProgramLevel(enum.Enum):
    certificate = "certificate"
    diploma = "diploma"
    degree = "degree"


class Status(enum.Enum):
    Admitted = "Admitted"
    Wait_Listed = "Wait Listed"
    Private = "Private"
    DQ = "DQ"


class Sponsor(enum.Enum):
    higher_life = "Higher Life"
    other = "Other"


class NextOfKinRelationship(enum.Enum):
    Father = "Father"
    Mother = "Mother"
    Brother = "Brother"
    Sister = "Sister"
    Spouse = "Spouse"
    Child = "Child"
    Other = "Other"


class MaritalStatus(enum.Enum):
    Single = "Single"
    Married = "Married"
    Divorced = "Divorced"
    Widowed = "Widowed"
    Other = "Other"


class Gender(enum.Enum):
    Male = "Male"
    Female = "Female"


class Religion(enum.Enum):
    Christian = "Christian"
    Muslim = "Muslim"
    Hindu = "Hindu"
    Buddhist = "Buddhist"
    Other = "Other"


class Faculty(Base):
    __tablename__ = "faculties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, onupdate=func.now()
    )

    programs = relationship(
        "Program", back_populates="faculty", cascade="all, delete-orphan"
    )


class Program(Base):
    __tablename__ = "programs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    level: Mapped[ProgramLevel] = mapped_column(nullable=False)
    faculty_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("faculties.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, onupdate=func.now()
    )

    faculty = relationship("Faculty", back_populates="programs")
    students = relationship(
        "Student", back_populates="program", cascade="all, delete-orphan"
    )


def generate_nanoid():
    return str(uuid.uuid4()).replace("-", "")[:21]


class Student(Base):
    __tablename__ = "students"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_nanoid)
    no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    std_no: Mapped[Optional[int]] = mapped_column(Integer)
    surname: Mapped[str] = mapped_column(String, nullable=False, index=True)
    names: Mapped[str] = mapped_column(String, nullable=False, index=True)
    candidate_no: Mapped[Optional[str]] = mapped_column(String, index=True)
    receipt_no: Mapped[Optional[str]] = mapped_column(String, index=True)
    sponsor: Mapped[Optional[Sponsor]] = mapped_column()
    phone_number: Mapped[str] = mapped_column(String, nullable=False, index=True)
    status: Mapped[Status] = mapped_column(nullable=False)
    accepted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    reference: Mapped[Optional[str]] = mapped_column(String, index=True)
    program_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("programs.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, onupdate=func.now()
    )

    program = relationship("Program", back_populates="students")
    student_info = relationship(
        "StudentInfo",
        back_populates="student",
        uselist=False,
        cascade="all, delete-orphan",
    )


class StudentInfo(Base):
    __tablename__ = "student_info"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_nanoid)
    student_id: Mapped[str] = mapped_column(
        String, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    national_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    reference: Mapped[Optional[str]] = mapped_column(String)
    name: Mapped[str] = mapped_column(String, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)
    phone1: Mapped[str] = mapped_column(String, nullable=False)
    phone2: Mapped[Optional[str]] = mapped_column(String)
    religion: Mapped[Religion] = mapped_column(nullable=False)
    date_of_birth: Mapped[datetime] = mapped_column(Integer, nullable=False)
    gender: Mapped[Gender] = mapped_column(nullable=False)
    marital_status: Mapped[MaritalStatus] = mapped_column(nullable=False)
    birth_place: Mapped[str] = mapped_column(String, nullable=False)
    home_town: Mapped[str] = mapped_column(String, nullable=False)
    high_school: Mapped[str] = mapped_column(String, nullable=False)
    next_of_kin_name: Mapped[str] = mapped_column(String, nullable=False)
    next_of_kin_phone: Mapped[str] = mapped_column(String, nullable=False)
    next_of_kin_relationship: Mapped[NextOfKinRelationship] = mapped_column(
        nullable=False
    )
    paid: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    student = relationship("Student", back_populates="student_info")
