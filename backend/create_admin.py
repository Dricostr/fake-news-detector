# create_admin.py
from app.database import SessionLocal
from app.models.user import User, UserRole
from app.models.prediction import Prediction  # ← Ajoutez cet import
from app.utils.security import get_password_hash

db = SessionLocal()

admin = User(
    email="admin@example.com",
    username="admin",
    hashed_password=get_password_hash("admin123"),
    role=UserRole.ADMIN
)

db.add(admin)
db.commit()
db.close()  # ← N'oubliez pas de fermer la session

print("Admin créé avec succès!")