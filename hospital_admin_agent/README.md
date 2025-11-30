python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# requirements should include google-adk (or path), pydantic, python-dotenv, sqlite3 is builtin

python -c "from db.database import init_db; init_db()"
# Optionally populate demo rows:
python example_data.py

python main.py


#--------------------------------------------------#
"What is the status of room R101?"
→ Manager routes to room_status_agent → calls tool_get_room_status("R101") → returns occupancy details.

"Schedule OT1 for patient P002 at 2025-11-22 14:00"
→ Manager routes to ot_agent → calls tool_schedule_ot("OT1","P002","2025-11-22T14:00") → confirmation.

"List pending tasks for lab_team"
→ notifier_agent → tool_list_pending_tasks("lab_team") → lists tasks.

"Generate today's patient workflow summary"
→ workflow_agent runs tools, composes summary (structured JSON) and saves summary row.

"Create task for P001: discharge planning assigned to nurse_team"
→ notifier_agent creates a task row in tasks.