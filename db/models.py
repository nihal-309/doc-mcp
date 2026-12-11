from sqlalchemy import func, Boolean, Float, ForeignKey, true
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql.schema import UniqueConstraint
from db.database import Base
from sqlalchemy import Column, Integer, String, Text, DateTime

class Document(Base):
    __tablename__="docs"

    fileId = Column(String, primary_key=True, index=True)
    fileName = Column(String, index=True, nullable=False)
    fileType = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    stored = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

