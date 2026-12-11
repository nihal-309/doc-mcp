"""Eval suite.

Importing this package points the app at a throwaway SQLite database, so evals
can never touch your real Postgres data. This must run before anything imports
db.database, which is why it lives in __init__.py.
"""
import os
from pathlib import Path

EVAL_DB_PATH = Path(__file__).parent / "eval.db"
EVAL_DATABASE_URL = f"sqlite:///{EVAL_DB_PATH.as_posix()}"

os.environ["DATABASE_URL"] = EVAL_DATABASE_URL
