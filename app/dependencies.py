from fastapi import HTTPException, status
from fastapi.params import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from BlogPost.app.auth import verify_token, get_user_by_username
from BlogPost.app.database import get_db
from BlogPost.app.models import models

security = HTTPBearer()

async def get_current_user(
    credential: HTTPAuthorizationCredentials=Depends(security),
    db: AsyncSession = Depends(get_db),
)->models.User:
    credentials_exception=HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credential",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token=credential.credentials

    token_data=verify_token(token, credentials_exception)
    user=await  get_user_by_username(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user