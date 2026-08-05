# Seeds StockFlow with the reviewer administrator account.
import asyncio
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from sqlalchemy import delete, select
from app.core.security import get_password_hash
from app.database import Base, AsyncSessionLocal, engine
from app.models import DiscountCode, Product, User, Role

ADMIN_EMAIL = 'admin@stockflow.dev'
ADMIN_PASSWORD = 'password123'

async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as db:
        await db.execute(delete(DiscountCode))
        await db.execute(delete(Product))
        await db.execute(delete(User).where(User.email != ADMIN_EMAIL))
        admin = (await db.execute(select(User).where(User.email == ADMIN_EMAIL))).scalar_one_or_none()
        if admin is None:
            db.add(User(
                email=ADMIN_EMAIL,
                full_name='Admin User',
                hashed_password=get_password_hash(ADMIN_PASSWORD),
                role=Role.admin,
            ))
        else:
            admin.full_name = 'Admin User'
            admin.hashed_password = get_password_hash(ADMIN_PASSWORD)
            admin.role = Role.admin
            admin.is_active = True
        await db.commit()
        print('Seed completed')

if __name__ == '__main__':
    asyncio.run(main())
