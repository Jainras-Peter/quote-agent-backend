import asyncio
from src.config.mongo import get_database, connect_mongo, close_mongo

async def main():
    await connect_mongo()
    db = get_database()
    docs = await db["action_history"].find().sort([("created_at", -1)]).to_list(10)
    print("Action History Docs:")
    for doc in docs:
        print(doc)
    await close_mongo()

if __name__ == "__main__":
    import os
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    asyncio.run(main())
