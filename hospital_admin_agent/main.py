import asyncio
import re
from dotenv import load_dotenv
load_dotenv()

from db.database import init_db
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.manager_agent.agent import manager_agent
from tools import db_tools


TOOL_CALL_PATTERN = re.compile(r"```tool_(\w+)\((.*?)\)```", re.DOTALL)


def parse_tool_call(text):
    match = TOOL_CALL_PATTERN.search(text)
    if not match:
        return None, None

    tool_name = "tool_" + match.group(1)
    arg_string = match.group(2)

    args = {}
    for kv in arg_string.split(","):
        if "=" in kv:
            k, v = kv.split("=")
            args[k.strip()] = v.strip().strip("'").strip('"')

    return tool_name, args


async def run_console():
    init_db()

    session_service = InMemorySessionService()

    runner = Runner(
        agent=manager_agent,
        session_service=session_service,
        app_name="HospitalAdmin"
    )

    user_id = "admin01"
    session_id = "session123"

    # ✅ This is the correct call for YOUR ADK version
    await session_service.create_session(
        user_id=user_id,
        session_id=session_id,
        app_name="HospitalAdmin"
    )

    print("Hospital Admin CLI Ready")

    while True:
        msg = input("\nYou: ")

        if msg.lower() in ["exit", "quit"]:
            break

        user_msg = types.Content(
            role="user",
            parts=[types.Part(text=msg)]
        )

        async for ev in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_msg
        ):
            if hasattr(ev, "content") and ev.content:
                text = ev.content.parts[0].text
                print("Agent:", text)

                tool_name, args = parse_tool_call(text)
                if tool_name:
                    func = getattr(db_tools, tool_name, None)
                    if func:
                        result = func(**args)
                        print("🛠 DB result:", result)
                    else:
                        print(f"❌ Tool not registered: {tool_name}")


if __name__ == "__main__":
    asyncio.run(run_console())
