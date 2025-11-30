# agents/room_status_agent/agent.py
from google.adk.agents import Agent
from tools.db_tools import tool_get_room_status, tool_list_rooms, tool_update_room

root_agent = Agent(
    name="room_status_agent",
    model="gemini-2.0-flash",  # or use litellm model adapter per your env
    description="Fetch and update room status (rooms, beds, occupancy).",
    instruction="""
    You are a Hospital Room Status assistant.
    - If user asks "status of room X", call tool_get_room_status(room_id)
    - If user asks "list rooms", call tool_list_rooms()
    - If user asks to update a room, call tool_update_room(room_id, status, current_patient)
    Format concise confirmation or status response.
    """,
    tools=[tool_get_room_status, tool_list_rooms, tool_update_room],
)
