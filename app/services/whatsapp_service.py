import logging

from fastapi.concurrency import run_in_threadpool
from twilio.rest import Client

from app.core.config import settings

logger = logging.getLogger("gearzi-api")


def _whatsapp_address(number: str) -> str:
    """Twilio needs WhatsApp numbers as 'whatsapp:+<country><number>'."""
    number = (number or "").strip().replace(" ", "")
    return number if number.startswith("whatsapp:") else f"whatsapp:{number}"


def _date(value) -> str:
    return value.strftime("%a, %d %b %Y") if value else "—"


def _money(value) -> str:
    return f"₹{value:,.0f}" if value is not None else "—"


def _order_id(rental) -> str:
    return f"ORD-{rental.id:03d}"


def _days(rental) -> int:
    return max((rental.end_date.date() - rental.start_date.date()).days, 1)


class WhatsAppService:

    @staticmethod
    async def send_message(phone: str, message: str):
        """Send a WhatsApp message. Never raises — a failed notification must not
        fail the booking itself — but logs loudly so problems are visible."""
        if not (settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_WHATSAPP_NUMBER):
            logger.warning("WhatsApp not configured (TWILIO_* missing) — message not sent")
            return None
        if not phone:
            logger.warning("WhatsApp message skipped: no recipient number")
            return None

        def _send():
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            return client.messages.create(
                body=message.strip(),
                from_=_whatsapp_address(settings.TWILIO_WHATSAPP_NUMBER),
                to=_whatsapp_address(phone),
            )

        try:
            # Twilio's client is blocking; keep it off the event loop
            result = await run_in_threadpool(_send)
            logger.info(f"WhatsApp sent to {phone} (sid {result.sid})")
            return result.sid
        except Exception as e:
            logger.error(f"WhatsApp send to {phone} failed: {e}")
            return None

    # ── 1. Customer books → owner is notified ─────────────────────────
    @staticmethod
    async def notify_owner_new_request(rental):
        product = rental.product
        customer = rental.user
        message = f"""
🔔 *New booking request* — {_order_id(rental)}

📷 *{product.name}*
🗓 {_date(rental.start_date)} → {_date(rental.end_date)} ({_days(rental)} day{'s' if _days(rental) > 1 else ''})
💰 Daily rate: {_money(product.daily_rate)}

👤 {customer.name}
📞 {rental.customer_phone}
"""
        if customer.email:
            message += f"✉️ {customer.email}\n"
        if rental.customer_location:
            message += f"\n📍 *Location:* {rental.customer_location}\n"
        if rental.customer_latitude is not None and rental.customer_longitude is not None:
            message += (
                "🗺 Map: https://maps.google.com/?q="
                f"{rental.customer_latitude:.6f},{rental.customer_longitude:.6f}\n"
            )
        if rental.notes:
            message += f"\n📝 {rental.notes}\n"
        message += "\nCheck availability with the shop, then approve or reject the order"
        if settings.FRONTEND_URL:
            message += f":\n{settings.FRONTEND_URL.rstrip('/')}/admin/dashboard"
        else:
            message += " in the Gearzi admin dashboard."

        return await WhatsAppService.send_message(settings.GEARZI_ADMIN_WHATSAPP, message)

    # ── 2a. Owner approves → customer is notified ─────────────────────
    @staticmethod
    async def notify_customer_approved(rental):
        product = rental.product
        shop = product.shop
        message = f"""
✅ *Your Gearzi booking is confirmed!* — {_order_id(rental)}

Hi {rental.user.name}, good news — your gear is available.

📷 *{product.name}*
🗓 {_date(rental.start_date)} → {_date(rental.end_date)} ({_days(rental)} day{'s' if _days(rental) > 1 else ''})
"""
        if rental.quoted_amount is not None:
            message += f"💰 Total: {_money(rental.quoted_amount)}\n"
        if rental.advance_amount is not None:
            message += f"💳 Advance to pay: {_money(rental.advance_amount)}\n"
        if product.deposit_amount:
            message += f"🔒 Refundable deposit: {_money(product.deposit_amount)}\n"
        if shop:
            message += f"\n📍 Pickup: {shop.name}, {shop.location}\n📞 Shop: {shop.phone}\n"
        if rental.admin_notes:
            message += f"\n📝 {rental.admin_notes}\n"
        message += "\nPlease bring a valid photo ID at pickup. Thank you for choosing Gearzi!"

        return await WhatsAppService.send_message(rental.customer_phone, message)

    # ── 2b. Owner rejects → customer is notified ──────────────────────
    @staticmethod
    async def notify_customer_rejected(rental):
        message = f"""
❌ *Gearzi booking update* — {_order_id(rental)}

Hi {rental.user.name}, sorry — *{rental.product.name}* isn't available for {_date(rental.start_date)} → {_date(rental.end_date)}.
"""
        if rental.admin_notes:
            message += f"\n📝 {rental.admin_notes}\n"
        message += "\nPlease try different dates or similar gear on the Gearzi website."

        return await WhatsAppService.send_message(rental.customer_phone, message)
