# agents/workflow_agent/agent.py
from google.adk.agents import LlmAgent
from tools.db_tools import (
    tool_save_workflow_summary,
    tool_get_workflow_summary,
    tool_list_rooms,
    tool_list_pending_tasks,
    tool_get_ot,
)
from pydantic import BaseModel

class DailySummary(BaseModel):
    date: str
    summary: str

root_agent = LlmAgent(
    name="workflow_agent",
    model="gemini-2.0-flash",
    description="Generates daily patient workflow summaries for admin.",
    instruction="""
    You are an administrative assistant that builds a daily operations summary.
    Use tools to gather:
    - occupancy and room status (tool_list_rooms)
    - pending tasks (tool_list_pending_tasks)
    - OT schedules (tool_get_ot) as needed
    Then produce a concise summary listing:
    - current occupancy (beds occupied/available)
    - critical pending tasks (transport, labs, discharges)
    - OT schedule highlights
    Return JSON matching {date, summary}
    """,
    tools=[tool_list_rooms, tool_list_pending_tasks, tool_get_ot, tool_save_workflow_summary, tool_get_workflow_summary],
    output_schema=DailySummary,
    output_key="daily_summary",
)
