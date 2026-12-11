from dataclasses import fields
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session
from db.models import Document
from sqlalchemy import Text

def get_doc_content(session: Session, file_id: str) -> str:
    file_id = file_id.strip()
    row = session.query(Document).filter((Document.fileId == file_id) | (Document.fileName == file_id)).first()
    if row is None: return "Document not found"
    return row.content

def get_doc_type(session: Session, file_id: str) -> str:
    file_id = file_id.strip()
    row = session.query(Document).filter((Document.fileId == file_id) | (Document.fileName == file_id)).first()
    if row is None: return "Document not found"
    return row.fileType

def list_doc_names(session: Session) -> list[str]:
    res = session.query(Document.fileName).all()
    return [name[0] for name in res]

def find_doc(session: Session, key: str):
    key = key.strip()
    return session.query(Document).filter((Document.fileId == key) | (Document.fileName == key)).first()
