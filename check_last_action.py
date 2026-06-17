import asyncio
from src.config.mongo import get_database, connect_mongo, close_mongo
from src.agent.context.context_builder import build_context

async def main():
    await connect_mongo()
    conv_id = "6a2fe00d33f5640aa1937bc1"
    ctx = await build_context(conv_id, "undo")
    print("--- LAST ACTION ---")
    print(ctx.get("last_action"))
    print("--- PENDING STATE ---")
    print(ctx.get("pending_state"))
    await close_mongo()

if __name__ == "__main__":
    import os
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    asyncio.run(main())
