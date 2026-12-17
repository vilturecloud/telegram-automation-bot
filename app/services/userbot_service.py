import asyncio
import logging

from app.userbot.client import (
    create_userbot_client,
)


class UserbotService:

    def __init__(
        self,
        config,
        owner_id,
    ):

        self.config = config

        self.owner_id = owner_id

        self.lock = asyncio.Lock()


    async def get_status(self):

        if self.config is None:
            return "disabled"

        if not self.config.session_path.exists():
            return "missing"

        async with self.lock:

            client = None

            try:

                client = create_userbot_client(
                    self.config
                )

                async def verify():

                    await client.connect()

                    if not await client.is_user_authorized():

                        return "unauthorized"

                    account = await client.get_me()

                    if (
                        account is None
                        or account.bot
                        or account.id != self.owner_id
                    ):

                        return "mismatch"

                    return "authorized"

                return await asyncio.wait_for(
                    verify(),
                    timeout=20,
                )

            except Exception as error:

                logging.warning(
                    "Userbot connection failed: %s",
                    type(error).__name__,
                )

                return "error"

            finally:

                if client is not None:

                    try:
                        await client.disconnect()

                    except Exception as error:

                        logging.warning(
                            "Userbot disconnect failed: %s",
                            type(error).__name__,
                        )