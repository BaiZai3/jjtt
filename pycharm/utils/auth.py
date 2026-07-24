#整合，根据Token 查询用户，返回
from fastapi import Header, Depends, APIRouter, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.functions import user
from starlette import status

from config.db_config import get_db
from crud import users

async def get_current_user(authorization: str = Header(...,alias="Authorization"),
						   db: AsyncSession = Depends(get_db)):
	#Bearer xxxx
	#token = authorization.split(" ")[1]
	token = authorization.replace("Bearer ","")
	user = await users.get_user_by_token(db, token)
	if not user:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="无效令牌或令牌已过期")

	return user
