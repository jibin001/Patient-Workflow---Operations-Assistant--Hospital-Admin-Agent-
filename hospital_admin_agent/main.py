# main.py
import asyncio
import re
from dotenv import load_dotenv #type:ignore
load_dotenv()

from db.database import init_db
from google.adk.runners import Runner #type:ignore
from google.adk.sessions import InMemorySessionService #type:ignore
from agents.manager_agent.agent import manager_agent
from tools import db_tools
from google.genai import types #type:ignore


def setup():
    init_db()


# -----------------------------------------------------------
# HELPER: Parse tool call from response text
# -----------------------------------------------------------
TOOL_CALL_PATTERN = re.compile(r"```tool_(\w+)\((.*?)\)```", re.DOTALL)

def parse_tool_call(text: str):
    match = TOOL_CALL_PATTERN.search(text)
    if not match:
        return None, None

    tool_name = "tool_" + match.group(1)
    raw_args = match.group(2).strip()

    if raw_args == "":
        return tool_name, {}

    # Convert arguments like: room_id='R101', status='occupied'
    args = {}
    for part in raw_args.split(","):
        key, value = part.split("=")
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        args[key] = value

    return tool_name, args


# -----------------------------------------------------------
# MAIN CONSOLE LOOP
# -----------------------------------------------------------
async def run_console():
    setup()
    session_service = InMemorySessionService()

    runner = Runner(
        agent=manager_agent,
        app_name="HospitalAdmin",
        session_service=session_service
    )

    user_id = "admin1"
    session_id = "session_main"

    await session_service.create_session(
        user_id=user_id,
        session_id=session_id,
        app_name="HospitalAdmin"
    )

    print("Hospital Admin Agent CLI. Type 'exit' to quit.")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("exit", "quit"):
            break

        user_msg = types.Content(
            role="user",
            parts=[types.Part(text=user_input)]
        )

        async for ev in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_msg
        ):

            # ---------- (1) MODEL NORMAL RESPONSE ----------
            if hasattr(ev, "content") and ev.content:
                text = ev.content.parts[0].text
                print("Agent:", text)

                # try parsing tool call
                tool_name, args = parse_tool_call(text)
                if tool_name:
                    print(f"\n⚙️ Tool Requested: {tool_name}({args})")

                    tool_func = getattr(db_tools, tool_name, None)
                    if not tool_func:
                        print(f"❌ Tool not found: {tool_name}")
                        continue

                    # Execute tool
                    result = tool_func(**args)
                    print("🟦 Tool Result:", result)

                continue

        print()


if __name__ == "__main__":
    asyncio.run(run_console())
