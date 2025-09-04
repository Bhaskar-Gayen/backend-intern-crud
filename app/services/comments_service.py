from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from ..schemas import schemas
from ..models import models
from typing import List


async def create_comment(db: AsyncSession, comment: schemas.CommentCreate, post_id: int,
                         user_id: int) -> models.Comment:
    """Create a new comment on a post"""
    db_comment = models.Comment(
        content=comment.content,
        post_id=post_id,
        user_id=user_id
    )
    db.add(db_comment)
    await db.commit()
    await db.refresh(db_comment)
    return db_comment


async def get_post_comments(db: AsyncSession, post_id: int) -> tuple[List[models.Comment], int]:
    """Get all comments for a post"""

    count_result = await db.execute(
        select(func.count(models.Comment.id)).where(models.Comment.post_id == post_id)
    )
    total = count_result.scalar()


    result = await db.execute(
        select(models.Comment)
        .options(selectinload(models.Comment.author))
        .where(models.Comment.post_id == post_id)
        .order_by(models.Comment.created_at.asc())
    )
    comments = result.scalars().all()

    return comments, total