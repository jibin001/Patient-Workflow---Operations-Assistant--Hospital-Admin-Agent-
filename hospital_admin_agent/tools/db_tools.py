# hospital_admin_agent/tools/db_tools.py
from typing import Dict, Any, Optional
from google.adk.tools.tool_context import ToolContext

# Import the DB layer functions you implemented
from db.database import (
    get_room,
    list_rooms,
    set_room_status,
    get_ot,
    set_ot_status,
    create_task as db_create_task,
    list_pending_tasks,
    update_task_status,
    save_workflow_summary,
    get_workflow_summary,
)


# ---------------- ROOM TOOLS ---------------- #
def tool_get_room_status(room_id: str) -> Dict[str, Any]:
    """
    Return a dict describing the room. If not present, create with default 'available'.
    """
    room = get_room(room_id)
    if not room:
        # create default room
        set_room_status(room_id, "available")
        return {"room_id": room_id, "status": "available"}
    return {"room_id": room["room_no"], "status": room["status"]}


def tool_list_rooms() -> Dict[str, Any]:
    """Return a list of rooms."""
    return {"rooms": list_rooms()}


def tool_update_room(room_id: str, status: str, current_patient: Optional[str] = None) -> Dict[str, Any]:
    """
    Update a room's status. 'current_patient' is accepted for compatibility but DB only stores status.
    """
    set_room_status(room_id, status)
    return {"room_id": room_id, "status": status}


# ---------------- OT TOOLS ---------------- #
def tool_get_ot(ot_id: str) -> Dict[str, Any]:
    """Return OT info or create a default OT if missing."""
    ot = get_ot(ot_id)
    if not ot:
        set_ot_status(ot_id, "idle")
        return {"ot_id": ot_id, "status": "idle"}
    return {"ot_id": ot["ot_no"], "status": ot["status"]}


def tool_update_ot_status(ot_id: str, status: str) -> Dict[str, Any]:
    """Set OT status."""
    set_ot_status(ot_id, status)
    return {"ot_id": ot_id, "status": status}


def tool_schedule_ot(ot_id: str, patient_id: str, scheduled_time: str) -> Dict[str, Any]:
    """
    Basic scheduling helper: mark OT status as scheduled with encoded info.
    (If you later add a schedule table, swap to that.)
    """
    status_text = f"scheduled for {patient_id} at {scheduled_time}"
    set_ot_status(ot_id, status_text)
    return {"ot_id": ot_id, "status": status_text, "patient_id": patient_id, "scheduled_time": scheduled_time}


# ---------------- TASK TOOLS ---------------- #
def tool_create_task(patient_id: str, task_type: str, assigned_to: str, details: str = "", tool_context: ToolContext = None) -> Dict[str, Any]:
    """
    Create a pending task.
    Note: DB create_task signature is (task_type, status, patient_id, details).
    We store assigned_to only in the returned metadata (DB schema doesn't track assigned_to).
    """
    res = db_create_task(task_type=task_type, status="pending", patient_id=patient_id, details=details)
    # Optionally record in tool_context state for auditing
    if tool_context is not None:
        history = tool_context.state.get("ops_history", [])
        history.append({"action": "create_task", "task": {"patient_id": patient_id, "task_type": task_type, "details": details}})
        tool_context.state["ops_history"] = history
    return {"status": "ok", "task": res, "assigned_to": assigned_to}


def tool_list_pending_tasks(assigned_to: Optional[str] = None) -> Dict[str, Any]:
    """
    Return pending tasks. DB doesn't filter by assigned_to; keep parameter for compatibility.
    """
    tasks = list_pending_tasks()
    return {"tasks": tasks}


def tool_update_task(task_id: int, status: str, tool_context: ToolContext = None) -> Dict[str, Any]:
    """Update task status and optionally log to tool_context."""
    update_task_status(task_id, status)
    if tool_context is not None:
        history = tool_context.state.get("ops_history", [])
        history.append({"action": "update_task", "task_id": task_id, "status": status})
        tool_context.state["ops_history"] = history
    return {"task_id": task_id, "status": status}


# ---------------- WORKFLOW TOOLS ---------------- #
def tool_save_workflow_summary(date: str, summary: str) -> Dict[str, Any]:
    """Save a daily workflow summary."""
    save_workflow_summary(date, summary)
    return {"status": "ok", "date": date}


def tool_get_workflow_summary(date: str) -> Dict[str, Any]:
    """Fetch a workflow summary for a date."""
    s = get_workflow_summary(date)
    if s:
        return {"date": date, "summary": s}
    return {"error": "not found"}
