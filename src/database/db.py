"""Database connection and session management"""
import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from .models import Base


class Database:
    """Database manager"""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            # Default database location
            home = Path.home()
            db_dir = home / ".personal-assistant"
            db_dir.mkdir(exist_ok=True)
            db_path = str(db_dir / "assistant.db")
        
        self.db_path = db_path
        self.engine = create_engine(f"sqlite:///{db_path}", echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
    def init_db(self):
        """Initialize database tables"""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self) -> Session:
        """Get database session"""
        return self.SessionLocal()
    
    @contextmanager
    def session_scope(self):
        """Provide a transactional scope for database operations"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


# Global database instance
_db_instance = None


def get_db() -> Database:
    """Get or create database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
        _db_instance.init_db()
    return _db_instance


def init_database(db_path: str = None):
    """Initialize database with custom path"""
    global _db_instance
    _db_instance = Database(db_path)
    _db_instance.init_db()
    return _db_instance
