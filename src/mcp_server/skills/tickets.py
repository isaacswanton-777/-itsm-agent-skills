import json
import os
from datetime import datetime
from typing import List, Optional, Literal, Dict, Any
from pydantic import BaseModel
from .base import BaseSkill

# Data Models
class Ticket(BaseModel):
    id: str
    title: str
    description: str
    status: Literal["open", "in_progress", "resolved", "closed"]
    priority: Literal["low", "medium", "high", "critical"]
    category: Optional[str] = None
    comments: List[str] = []
    created_at: str
    updated_at: str

DB_FILE = "tickets_db.json"

class TicketSkill(BaseSkill):
    def __init__(self):
        super().__init__()
        # Ensure DB exists
        if not os.path.exists(DB_FILE):
            self._create_mock_data()

    @property
    def name(self) -> str:
        return "ticket_management"

    @property
    def description(self) -> str:
        return "Manage IT support tickets: create, list, update, and comment on tickets."

    def get_tools(self) -> List[Any]:
        return [
            self.list_tickets,
            self.create_ticket,
            self.get_ticket,
            self.update_ticket_status,
            self.add_ticket_comment,
            self.update_ticket_category
        ]

    # --- Helper Methods ---
    def _load_db(self) -> List[Ticket]:
        if os.path.exists(DB_FILE):
            try:
                with open(DB_FILE, "r") as f:
                    data = json.load(f)
                    return [Ticket(**t) for t in data]
            except Exception:
                return []
        return []

    def _save_db(self, tickets: List[Ticket]):
        with open(DB_FILE, "w") as f:
            json.dump([t.model_dump() for t in tickets], f, indent=2)

    def _create_mock_data(self):
         # Add some mock data if empty
        self.create_ticket("Login failed", "User cannot login to the portal", "high")
        self.create_ticket("Printer offline", "HQ printer is not responding", "low")

    # --- Tools ---
    def list_tickets(self, status: Optional[str] = None) -> List[Ticket]:
        """List all tickets, optionally filtered by status."""
        tickets = self._load_db()
        if status:
            return [t for t in tickets if t.status == status]
        return tickets

    def create_ticket(self, title: str, description: str, priority: Literal["low", "medium", "high", "critical"]) -> Ticket:
        """Create a new ticket."""
        tickets = self._load_db()
        new_id = str(len(tickets) + 1)
        now = datetime.now().isoformat()
        ticket = Ticket(
            id=new_id,
            title=title,
            description=description,
            status="open",
            priority=priority,
            created_at=now,
            updated_at=now
        )
        tickets.append(ticket)
        self._save_db(tickets)
        return ticket

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """Get details of a specific ticket."""
        tickets = self._load_db()
        for t in tickets:
            if t.id == ticket_id:
                return t
        return None

    def update_ticket_status(self, ticket_id: str, status: Literal["open", "in_progress", "resolved", "closed"]) -> str:
        """Update the status of a ticket."""
        tickets = self._load_db()
        for t in tickets:
            if t.id == ticket_id:
                t.status = status
                t.updated_at = datetime.now().isoformat()
                self._save_db(tickets)
                return f"Ticket {ticket_id} status updated to {status}"
        return f"Ticket {ticket_id} not found"

    def add_ticket_comment(self, ticket_id: str, comment: str) -> str:
        """Add a comment to a ticket."""
        tickets = self._load_db()
        for t in tickets:
            if t.id == ticket_id:
                t.comments.append(comment)
                t.updated_at = datetime.now().isoformat()
                self._save_db(tickets)
                return f"Comment added to ticket {ticket_id}"
        return f"Ticket {ticket_id} not found"

    def update_ticket_category(self, ticket_id: str, category: str) -> str:
        """Update the category of a ticket."""
        tickets = self._load_db()
        for t in tickets:
            if t.id == ticket_id:
                t.category = category
                t.updated_at = datetime.now().isoformat()
                self._save_db(tickets)
                return f"Ticket {ticket_id} category updated to {category}"
        return f"Ticket {ticket_id} not found"
