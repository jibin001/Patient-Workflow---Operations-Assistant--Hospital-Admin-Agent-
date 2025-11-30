from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool

from ..room_status_agent.agent import root_agent as room_agent
from ..ot_agent.agent import root_agent as ot_agent
from ..workflow_agent.agent import root_agent as workflow_agent
from ..notifier_agent.agent import root_agent as notifier_agent

# REAL DB TOOLS
from tools import db_tools

manager_agent = Agent(
    name="hospital_admin_manager",
    model="gemini-2.0-flash",
    description="Manager agent that handles hospital operations.",

    instruction="""
You are the Hospital Admin Manager Agent.

CRITICAL RULES — FOLLOW EXACTLY:

1️⃣ When the user asks for ANY operation involving:
- room status
- rooms list
- OT operations
- tasks
- workflow summaries

→ You MUST call the correct tool using ADK tool_call format.

2️⃣ NEVER output tool calls inside markdown blocks.  
❌ Wrong:
```tool_get_room_status(room_id="R101")```

3️⃣ NEVER explain tools. NEVER add text before/after the tool call.  
ONLY return the tool call event.

4️⃣ Correct format example:
<tool_call>
name: "tool_get_room_status"
arguments: {"room_id": "R101"}
</tool_call>

5️⃣ Only use sub-agents if the task clearly requires multi-step reasoning.

6️⃣ If unsure, default to calling the DB tool.

Follow these rules strictly.
""",

    sub_agents=[
        room_agent,
        ot_agent,
        workflow_agent,
        notifier_agent
    ],

    tools=[
        # Database tools
        db_tools.tool_get_room_status,
        db_tools.tool_list_rooms,
        db_tools.tool_update_room,
        db_tools.tool_schedule_ot,
        db_tools.tool_update_ot_status,
        db_tools.tool_get_ot,
        db_tools.tool_create_task,
        db_tools.tool_list_pending_tasks,
        db_tools.tool_update_task,
        db_tools.tool_save_workflow_summary,
        db_tools.tool_get_workflow_summary,

        # Sub-agents as tools
        AgentTool(room_agent),
        AgentTool(ot_agent),
        AgentTool(workflow_agent),
        AgentTool(notifier_agent),
    ]
)
