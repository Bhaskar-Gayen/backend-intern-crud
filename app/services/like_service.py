from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.exc import IntegrityError
from ..models import models


async def toggle_like(db: AsyncSession, post_id: int, user_id: int) -> tuple[bool, int]:
    """Toggle like on post. Returns (is_liked, total_likes_count)"""

    existing_like = await db.execute(
        select(models.Like).where(
            models.Like.post_id == post_id,
            models.Like.user_id == user_id
        )
    )
    like = existing_like.scalar_one_or_none()

    if like:

        await db.delete(like)
        await db.commit()
        is_liked = False
    else:

        try:
            new_like = models.Like(post_id=post_id, user_id=user_id)
            db.add(new_like)
            await db.commit()
            is_liked = True
        except IntegrityError:
            await db.rollback()

            is_liked = True


    likes_count = await db.execute(
        select(func.count(models.Like.id)).where(models.Like.post_id == post_id)
    )
    total_likes = likes_count.scalar()

    return is_liked, total_likes


async def get_post_likes_count(db: AsyncSession, post_id: int) -> int:
    """Get total likes count for a post"""
    result = await db.execute(
        select(func.count(models.Like.id)).where(models.Like.post_id == post_id)
    )
    return result.scalar()


async def check_user_liked_post(db: AsyncSession, post_id: int, user_id: int) -> bool:
    """Check if user has liked a specific post"""
    result = await db.execute(
        select(models.Like).where(
            models.Like.post_id == post_id,
            models.Like.user_id == user_id
        )
    )
    return result.scalar_one_or_none() is not None