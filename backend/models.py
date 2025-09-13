# backend/models.py
from sqlalchemy import Column, String, Integer, Date, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, date

DATABASE_URL = "sqlite:///./attendance.db"

Base = declarative_base()
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    attendance_date = Column(Date, default=date.today)
    timestamp = Column(DateTime, default=datetime.now)
