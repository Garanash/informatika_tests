from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(255), nullable=False, index=True)
    task_number = Column(Integer, nullable=False)
    exam_type = Column(String(10), nullable=False)  # ОГЭ или ЕГЭ
    content = Column(Text, nullable=False)
    image_url = Column(String(500), nullable=True)
    correct_answer = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    test_variants = relationship("TestVariantTask", back_populates="task")


class TestVariant(Base):
    __tablename__ = "test_variants"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    exam_type = Column(String(10), nullable=False)
    share_link = Column(String(100), unique=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    
    tasks = relationship("TestVariantTask", back_populates="test_variant", cascade="all, delete-orphan")
    attempts = relationship("TestAttempt", back_populates="test_variant", cascade="all, delete-orphan")


class TestVariantTask(Base):
    __tablename__ = "test_variant_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    test_variant_id = Column(Integer, ForeignKey("test_variants.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    order = Column(Integer, nullable=False)
    
    test_variant = relationship("TestVariant", back_populates="tasks")
    task = relationship("Task", back_populates="test_variants")


class TestAttempt(Base):
    __tablename__ = "test_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    test_variant_id = Column(Integer, ForeignKey("test_variants.id"), nullable=False)
    student_name = Column(String(255), nullable=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    is_completed = Column(Boolean, default=False)
    total_score = Column(Integer, default=0)
    max_score = Column(Integer, default=0)
    
    test_variant = relationship("TestVariant", back_populates="attempts")
    answers = relationship("TestAnswer", back_populates="attempt", cascade="all, delete-orphan")


class TestAnswer(Base):
    __tablename__ = "test_answers"
    
    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("test_attempts.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    student_answer = Column(Text, nullable=True)
    is_correct = Column(Boolean, nullable=True)
    points = Column(Integer, default=0)
    
    attempt = relationship("TestAttempt", back_populates="answers")
    task = relationship("Task")

