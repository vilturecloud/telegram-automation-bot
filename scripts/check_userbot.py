import asyncio

from app.core.config import (
    load_config,
)

from app.core.userbot_config import (
    load_userbot_config,
)

from app.services.userbot_service import (
    UserbotService,
)


async def main():

    config = load_config()

    userbot_config = load_userbot_config()

    service = UserbotService(
        config=userbot_config,
        owner_id=config.owner_id,
    )

    print("==============================")
    print("USERBOT CONNECTION CHECK")
    print("==============================")

    status = await service.get_status()

    print(f"Session status : {status.upper()}")

    if status == "authorized":

        print("Connection     : SUCCESS")
        print("Owner          : VERIFIED")

    else:

        print("Connection     : NOT READY")

    print("==============================")


if __name__ == "__main__":

    asyncio.run(main())