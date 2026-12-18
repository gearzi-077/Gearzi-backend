"""
Create an admin account, or promote an existing user to admin.

Signup through the website always creates customers, so this is the only way to
make an admin. Run it once against the production database:

    DATABASE_URL=<supabase url> python create_admin.py

The password is prompted for (never passed on the command line or stored in history).
"""
import getpass
import re
import sys

from app.core.database import SessionLocal
from app.core.security import hash_password, validate_password_strength
from app.models.user import User


def main():
    name = input("Admin name: ").strip()
    email = input("Admin email (leave blank to use phone): ").strip().lower() or None
    phone = input("Admin phone, e.g. +919876543210 (optional if email given): ").strip() or None

    if not email and not phone:
        sys.exit("An email or phone number is required.")
    if phone and not re.match(r"^\+[1-9]\d{9,14}$", phone):
        sys.exit("Phone must be in international format, e.g. +919876543210")

    db = SessionLocal()
    try:
        existing = None
        if email:
            existing = db.query(User).filter(User.email == email).first()
        if not existing and phone:
            existing = db.query(User).filter(User.phone == phone).first()

        if existing:
            confirm = input(f"User '{existing.name}' already exists. Promote to admin? [y/N] ")
            if confirm.lower() != "y":
                sys.exit("Cancelled.")
            existing.role = "admin"
            existing.is_active = True
            db.commit()
            print(f"✅ {existing.name} is now an admin.")
            return

        password = getpass.getpass("Password: ")
        ok, message = validate_password_strength(password)
        if not ok:
            sys.exit(message)
        if getpass.getpass("Repeat password: ") != password:
            sys.exit("Passwords don't match.")

        db.add(User(
            name=name or "Gearzi Admin",
            email=email,
            phone=phone,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True,
        ))
        db.commit()
        print("✅ Admin account created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
