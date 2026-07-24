from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

# 1. 数据库连接配置
# 格式: mysql+asyncmy://用户名:密码@地址:端口/数据库名?charset=utf8mb4
ASYNC_DATABASE_URL = "mysql+asyncmy://root:123456@localhost:3306/news_app?charset=utf8mb4"

# 2. 创建异步引擎
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,          # True表示在控制台打印SQL语句，调试时很有用
    pool_size=10,       # 连接池大小
    max_overflow=20     # 允许溢出的最大连接数
)

# 3. 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False  # 提交后不自动过期属性，避免后续访问报错
)

# 4. 定义基类 (用于后续创建ORM模型)
class Base(DeclarativeBase):
    pass

# 5. 获取数据库会话的依赖函数 (通常用于 FastAPI)
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit() # 如果没有异常，自动提交事务
        except Exception:
            await session.rollback() # 发生异常，回滚事务
            raise
        finally:
            await session.close() # 无论是否成功，最后都要关闭连接