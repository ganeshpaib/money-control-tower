from app.database import SessionLocal
from app.models.category import Category

SYSTEM_CATEGORIES = [
    ("Investment (Coin)", "#f59e0b"),
    ("Loan (HDFC)", "#8b5cf6"),
    ("Credit Card (Cred)", "#ef4444"),
    ("Food & Entertainment", "#f97316"),
    ("Grocery", "#16a34a"),
    ("Fuel", "#0ea5e9"),
    ("House Expense", "#64748b"),
    ("Income / Salary", "#22c55e"),
    ("Refund / Cashback", "#06b6d4"),
    ("Other", "#94a3b8"),
]


def seed_categories(db=None):
    """Seed system categories. Accepts an optional Session so tests can pass in
    a test-database session instead of using the default production SessionLocal."""
    should_close = db is None
    if db is None:
        db = SessionLocal()
    try:
        for name, color in SYSTEM_CATEGORIES:
            existing = db.query(Category).filter(Category.name == name).first()
            if not existing:
                db.add(Category(name=name, color=color, is_system=True))
        db.commit()
    finally:
        if should_close:
            db.close()


if __name__ == "__main__":
    seed_categories()
    print(f"Seeded {len(SYSTEM_CATEGORIES)} system categories.")
