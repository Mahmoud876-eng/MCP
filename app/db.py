from __future__ import annotations
import json, sqlite3, uuid
from pathlib import Path
from .models import ContractDraft, ApprovalResult

DB_PATH = Path(__file__).resolve().parent.parent / "insurance_contracts.db"


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS signed_contracts (
            id TEXT PRIMARY KEY,
            contract_type TEXT NOT NULL,
            status TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def persist_signed_contract(draft: ContractDraft) -> ApprovalResult:
    contract_id = str(uuid.uuid4())
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO signed_contracts (id, contract_type, status, payload_json) VALUES (?, ?, ?, ?)",
        (contract_id, draft.contract_type, draft.status, json.dumps(draft.model_dump(), ensure_ascii=False))
    )
    conn.commit()
    conn.close()
    return ApprovalResult(approved=True, message="Contract approved and stored.", contract_id=contract_id)
