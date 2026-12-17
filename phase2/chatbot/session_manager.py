"""Local JSON conversation session persistence for Phase 2."""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_CONVERSATIONS_PATH = Path(__file__).resolve().parent.parent / "data" / "conversations.json"


class SessionManager:
    """Saves, loads, and manages conversation logs in a local JSON file."""

    def __init__(self, storage_path: Optional[Path] = None) -> None:
        self.storage_path = Path(storage_path) if storage_path else DEFAULT_CONVERSATIONS_PATH
        self.sessions: List[Dict[str, Any]] = []
        self.load()

    def load(self) -> None:
        """Load saved conversation sessions from disk."""
        if not self.storage_path.exists():
            self.sessions = []
            return
        try:
            raw = self.storage_path.read_text(encoding="utf-8").strip()
            data = json.loads(raw) if raw else []
            self.sessions = data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            self.sessions = []

    def save(self) -> None:
        """Persist conversation sessions to disk."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(
            json.dumps(self.sessions, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def save_conversation(
        self,
        messages: List[Dict[str, Any]],
        pet_name: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Create or update a conversation session in local storage."""
        if not messages:
            return None

        now = datetime.now().isoformat(timespec="seconds")
        first_user_msg = next((m.get("content", "") for m in messages if m.get("role") == "user"), "Chat session")
        title = (first_user_msg[:52] + "...") if len(first_user_msg) > 55 else first_user_msg

        if session_id:
            for sess in self.sessions:
                if sess.get("id") == session_id:
                    sess["updated_at"] = now
                    sess["pet_name"] = pet_name or sess.get("pet_name") or "General"
                    sess["title"] = title
                    sess["messages"] = messages
                    self.save()
                    return sess

        record = {
            "id": session_id or f"conv_{uuid.uuid4().hex[:8]}",
            "title": title,
            "pet_name": pet_name or "General",
            "created_at": now,
            "updated_at": now,
            "messages": messages,
        }
        self.sessions.insert(0, record)
        self.save()
        return record

    def list_sessions(self) -> List[Dict[str, Any]]:
        """Return saved conversation sessions ordered newest-first."""
        return list(self.sessions)

    def delete_session(self, session_id: str) -> bool:
        """Delete a saved conversation session by ID."""
        before = len(self.sessions)
        self.sessions = [s for s in self.sessions if s.get("id") != session_id]
        if len(self.sessions) < before:
            self.save()
            return True
        return False

    def clear_all(self) -> None:
        """Remove all saved conversation sessions."""
        self.sessions = []
        self.save()
