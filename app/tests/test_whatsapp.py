import asyncio

from app.services.whatsapp_service import (
    WhatsAppService
)


async def main():
    result = await WhatsAppService.send_message(
        "+919061847485",
        "Hello from Gearzi 🚀"
    )

    print(result)


asyncio.run(main())