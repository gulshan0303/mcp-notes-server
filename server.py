
import json
import uuid

from pathlib import Path
from datetime import datetime, timezone

from mcp.server.fastmcp import FastMCP


# ==========================================
# 1. Initialize MCP Server
# ==========================================

mcp = FastMCP("Personal Notes Server")

NOTES_FILE = Path(__file__).parent / "notes.json"


# ==========================================
# 2. Storage Helper Functions
# ==========================================

def load_notes() -> list:
    """Load notes from JSON storage."""

    if not NOTES_FILE.exists():
        save_notes([])

    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as file:
            notes = json.load(file)

        if not isinstance(notes, list):
            raise ValueError("Notes storage must contain a JSON list.")

        return notes

    except json.JSONDecodeError as error:
        raise ValueError("Notes storage contains invalid JSON.") from error


def save_notes(notes: list) -> None:
    """Persist notes into JSON storage."""

    with open(NOTES_FILE, "w", encoding="utf-8") as file:
        json.dump(notes, file, indent=4, ensure_ascii=False)


def find_note(notes: list, note_id: str):
    """Find a note using its ID."""

    return next(
        (note for note in notes if note["id"] == note_id),
        None
    )


def validate_text(value: str, field: str, max_length: int) -> str:
    """Validate note title or content."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} cannot be empty.")

    value = value.strip()

    if len(value) > max_length:
        raise ValueError(
            f"{field} cannot exceed {max_length} characters."
        )

    return value


# ==========================================
# 3. CREATE NOTE TOOL
# ==========================================

@mcp.tool()
def create_note(title: str, content: str) -> str:
    """Create a new personal note."""

    title = validate_text(title, "Title", 200)
    content = validate_text(content, "Content", 10000)

    notes = load_notes()

    note = {
        "id": str(uuid.uuid4()),
        "title": title,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": None
    }

    notes.append(note)
    save_notes(notes)

    return json.dumps({
        "success": True,
        "message": "Note created successfully.",
        "note": note
    }, indent=4)


# ==========================================
# 4. LIST NOTES TOOL
# ==========================================

@mcp.tool()
def list_notes() -> str:
    """List all saved personal notes."""

    notes = load_notes()

    if not notes:
        return "No notes found."

    return json.dumps(notes, indent=4, ensure_ascii=False)


# ==========================================
# 5. GET SINGLE NOTE TOOL
# ==========================================

@mcp.tool()
def get_note(note_id: str) -> str:
    """Retrieve a note using its ID."""

    notes = load_notes()
    note = find_note(notes, note_id)

    if not note:
        return "Note not found."

    return json.dumps(note, indent=4, ensure_ascii=False)


# ==========================================
# 6. UPDATE NOTE TOOL
# ==========================================

@mcp.tool()
def update_note(
    note_id: str,
    title: str = "",
    content: str = ""
) -> str:
    """Update an existing note."""

    notes = load_notes()
    note = find_note(notes, note_id)

    if not note:
        return "Note not found."

    if not title.strip() and not content.strip():
        return "Provide at least a new title or content."

    if title.strip():
        note["title"] = validate_text(title, "Title", 200)

    if content.strip():
        note["content"] = validate_text(content, "Content", 10000)

    note["updated_at"] = datetime.now(timezone.utc).isoformat()

    save_notes(notes)

    return json.dumps({
        "success": True,
        "message": "Note updated successfully.",
        "note": note
    }, indent=4, ensure_ascii=False)


# ==========================================
# 7. DELETE NOTE TOOL
# ==========================================

@mcp.tool()
def delete_note(note_id: str) -> str:
    """Delete an existing note using its ID."""

    notes = load_notes()
    note = find_note(notes, note_id)

    if not note:
        return "Note not found."

    updated_notes = [
        item for item in notes
        if item["id"] != note_id
    ]

    save_notes(updated_notes)

    return f"Note '{note['title']}' deleted successfully."


# ==========================================
# 8. RESOURCE: ALL NOTES
# ==========================================

@mcp.resource("notes://all")
def get_all_notes() -> str:
    """Expose all notes as an MCP resource."""

    notes = load_notes()

    return json.dumps(notes, indent=4, ensure_ascii=False)


# ==========================================
# 9. RESOURCE TEMPLATE: RECENT NOTES
# ==========================================

@mcp.resource("notes://recent/{count}")
def get_recent_notes(count: int) -> str:
    """Expose the latest N notes as a resource."""

    if count < 1 or count > 100:
        raise ValueError("Count must be between 1 and 100.")

    notes = load_notes()

    recent_notes = notes[-count:]

    return json.dumps(
        recent_notes,
        indent=4,
        ensure_ascii=False
    )


# ==========================================
# 10. RESOURCE TEMPLATE: SINGLE NOTE
# ==========================================

@mcp.resource("notes://{note_id}")
def get_note_resource(note_id: str) -> str:
    """Expose a single note as an MCP resource."""

    notes = load_notes()
    note = find_note(notes, note_id)

    if not note:
        raise ValueError("Note not found.")

    return json.dumps(note, indent=4, ensure_ascii=False)


# ==========================================
# 11. START MCP SERVER
# ==========================================

if __name__ == "__main__":
    mcp.run()
