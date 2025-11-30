# agents/ot_agent/agent.py
from google.adk.agents import Agent
from tools.db_tools import tool_get_ot, tool_schedule_ot, tool_update_ot_status

root_agent = Agent(
    name="ot_agent",
    model="gemini-2.0-flash",
    description="Manage operation theatre status and scheduling.",
    instruction="""
    You are an OT manager assistant.
    - Schedule operations: use tool_schedule_ot(ot_id, patient_id, scheduled_time)
    - Update OT status: tool_update_ot_status(ot_id, status)
    - Check OT: tool_get_ot(ot_id)
    Provide confirmations and guidance when scheduling conflicts appear.
    """,
    tools=[tool_get_ot, tool_schedule_ot, tool_update_ot_status],
)
