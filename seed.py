from app.core.database import SessionLocal
from app.models.category import Category
from app.models.brand import Brand
from app.models.shop import Shop

def seed():
    db = SessionLocal()
    try:
        # ── Categories ──────────────────────────
        categories = ['Camera', 'Lens', 'Drone', 'Phones', 'Accessories']
        for name in categories:
            exists = db.query(Category).filter(Category.name == name).first()
            if not exists:
                db.add(Category(name=name))

        # ── Brands ──────────────────────────────
        brands = [
            'Sony', 'Canon', 'Nikon', 'DJI', 'Sigma',
            'Godox', 'Red', 'Arri', 'Blackmagic', 'Tamron',
            'Samyang', 'Apple'
        ]
        for name in brands:
            exists = db.query(Brand).filter(Brand.name == name).first()
            if not exists:
                db.add(Brand(name=name))

        # ── Shops ───────────────────────────────
        shops = [
            {
                'name': 'Gearzi Kozhikode',
                'owner_name': 'Admin',
                'location': 'Kozhikode',
                'phone': '+919000000001'
            },
            {
                'name': 'Gearzi Perambra',
                'owner_name': 'Admin',
                'location': 'Perambra',
                'phone': '+919000000002'
            },
            {
                'name': 'Gearzi Balussery',
                'owner_name': 'Admin',
                'location': 'Balussery',
                'phone': '+919000000003'
            },
        ]
        for s in shops:
            exists = db.query(Shop).filter(Shop.name == s['name']).first()
            if not exists:
                db.add(Shop(
                    name=s['name'],
                    owner_name=s['owner_name'],
                    location=s['location'],
                    phone=s['phone']
                ))

        db.commit()
        print('✅ Seed complete — categories, brands, shops added.')
    except Exception as e:
        db.rollback()
        print(f'❌ Seed failed: {e}')
    finally:
        db.close()

if __name__ == '__main__':
    seed()