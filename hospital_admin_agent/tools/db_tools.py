# tools/db_tools.py

from db.database import (
    init_db,
    get_room, list_rooms, set_room_status,
    schedule_ot, set_ot_status, get_ot,
    create_task, list_pending_tasks, update_task_status,
    save_workflow_summary, get_workflow_summary
)

from google.adk.tools.tool_context import ToolContext


def tool_get_room_status(room_id: str):
    room = get_room(room_id)
    return room or {"error": "not found"}


def tool_list_rooms():
    return {"rooms": list_rooms()}


def tool_update_room(room_id: str, status: str, current_patient: str = None):
    return set_room_status(room_id, status, current_patient)


def tool_schedule_ot(ot_id: str, patient_id: str, scheduled_time: str):
    return schedule_ot(ot_id, patient_id, scheduled_time)


def tool_update_ot_status(ot_id: str, status: str):
    return set_ot_status(ot_id, status)


def tool_get_ot(ot_id: str):
    ot = get_ot(ot_id)
    return ot or {"error": "not found"}


def tool_create_task(patient_id: str, task_type: str, assigned_to: str, details: str = "", tool_context: ToolContext = None):
    res = create_task(patient_id, task_type, assigned_to, details)
    return res


def tool_list_pending_tasks(assigned_to: str = None):
    return {"tasks": list_pending_tasks(assigned_to)}


def tool_update_task(task_id: int, status: str, tool_context: ToolContext = None):
    return update_task_status(task_id, status)


def tool_save_workflow_summary(date: str, summary: str):
    return save_workflow_summary(date, summary)


def tool_get_workflow_summary(date: str):
    result = get_workflow_summary(date)
    return result or {"error": "not found"}
