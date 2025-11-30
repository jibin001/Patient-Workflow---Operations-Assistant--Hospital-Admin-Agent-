# agents/notifier_agent/agent.py
from google.adk.agents import Agent
from tools.db_tools import tool_create_task, tool_list_pending_tasks, tool_update_task

root_agent = Agent(
    name="notifier_agent",
    model="gemini-2.0-flash",
    description="Create and list tasks and notify staff (transport, lab, discharge).",
    instruction="""
    You are a hospital operations notifier.
    - To create a task: call tool_create_task(patient_id, task_type, assigned_to, details)
    - To list pending tasks: call tool_list_pending_tasks(optional_assigned_to)
    - To update a task: call tool_update_task(task_id, status)
    Provide short confirmations and include task ids.
    """,
    tools=[tool_create_task, tool_list_pending_tasks, tool_update_task],
)
