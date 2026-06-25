from twilio.rest import Client

from app.core.config import settings


class WhatsAppService:

    @staticmethod
    async def send_message(
        phone: str,
        message: str
    ):
        try:
            client = Client(
                settings.TWILIO_ACCOUNT_SID,
                settings.TWILIO_AUTH_TOKEN
            )

            result = client.messages.create(
                body=message,
                from_=settings.TWILIO_WHATSAPP_NUMBER,
                to=f"whatsapp:{phone}"
            )

            return result.sid

        except Exception as e:
            print(f"WhatsApp Error: {e}")
            return None

    @staticmethod
    async def send_new_rental_request_to_admin(
        customer_phone: str,
        product_name: str,
        start_date,
        end_date,
        notes: str | None = None
    ):
        message = f"""
🔔 New Rental Request

Customer Phone: {customer_phone}

Product: {product_name}

Start Date: {start_date}

End Date: {end_date}
"""

        if notes:
            message += f"\nNotes: {notes}"

        return await WhatsAppService.send_message(
            settings.GEARZI_ADMIN_WHATSAPP,
            message
        )

    @staticmethod
    async def send_rental_approved(
        phone: str,
        product_name: str,
        quoted_amount,
        advance_amount
    ):
        message = f"""
🎉 Gearzi Rental Approved

Product: {product_name}

Status: APPROVED

Quoted Amount: AED {quoted_amount}

Advance Amount: AED {advance_amount}

Please contact the shop to proceed.
"""

        return await WhatsAppService.send_message(
            phone,
            message
        )

    @staticmethod
    async def send_rental_rejected(
        phone: str,
        product_name: str,
        admin_notes: str | None = None
    ):
        message = f"""
Gearzi Rental Rejected

Product: {product_name}

Status: REJECTED
"""

        if admin_notes:
            message += f"\nReason: {admin_notes}"

        return await WhatsAppService.send_message(
            phone,
            message
        )