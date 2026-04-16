"""Database models for Personal Assistant"""
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Priority(str, Enum):
    """Priority levels for tasks"""
    URGENT = "urgent"
    SOON = "soon"
    SOMEDAY = "someday"


class TimeWindow(str, Enum):
    """Time windows for flexible tasks"""
    THIS_WEEK = "this_week"
    THIS_MONTH = "this_month"
    THIS_QUARTER = "this_quarter"
    NO_DEADLINE = "no_deadline"


class TaskStatus(str, Enum):
    """Task status"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


class Event(Base):
    """Calendar events"""
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime)
    location = Column(String(200))
    google_calendar_id = Column(String(200), unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Task(Base):
    """Regular tasks with deadlines"""
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(20), default=TaskStatus.TODO.value)
    deadline = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class FlexibleTask(Base):
    """Tasks without strict deadlines"""
    __tablename__ = "flexible_tasks"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    context = Column(Text)  # Context for AI to understand the task
    priority = Column(String(20), default=Priority.SOMEDAY.value)
    time_window = Column(String(20), default=TimeWindow.NO_DEADLINE.value)
    ai_suggested_date = Column(DateTime)  # AI suggestion when to do it
    status = Column(String(20), default=TaskStatus.TODO.value)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Note(Base):
    """Notes and ideas"""
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    tags = Column(String(500))  # Comma-separated tags
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Reminder(Base):
    """Reminders for events and tasks"""
    __tablename__ = "reminders"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    remind_at = Column(DateTime, nullable=False)
    is_sent = Column(Boolean, default=False)
    event_id = Column(Integer, ForeignKey("events.id"))
    task_id = Column(Integer, ForeignKey("tasks.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    event = relationship("Event", backref="reminders")
    task = relationship("Task", backref="reminders")
