from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, delete
from sqlalchemy.orm import selectinload
from ..schemas import schemas
from ..models import models
from typing import List, Optional


async def create_post(db: AsyncSession, post: schemas.PostCreate, user_id: int) -> models.Post:
    """Create a new post"""
    db_post = models.Post(
        title=post.title,
        content=post.content,
        user_id=user_id
    )
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    return db_post


async def get_posts(db: AsyncSession, skip: int = 0, limit: int = 10) -> tuple[List[models.Post], int]:
    """Get all posts with pagination"""

    count_result = await db.execute(select(func.count(models.Post.id)))
    total = count_result.scalar()


    result = await db.execute(
        select(models.Post)
        .options(selectinload(models.Post.author))
        .order_by(models.Post.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    posts = result.scalars().all()


    for post in posts:
        likes_count = await db.execute(
            select(func.count(models.Like.id)).where(models.Like.post_id == post.id)
        )
        post.likes_count = likes_count.scalar()

        comments_count = await db.execute(
            select(func.count(models.Comment.id)).where(models.Comment.post_id == post.id)
        )
        post.comments_count = comments_count.scalar()

    return posts, total


async def get_post_by_id(db: AsyncSession, post_id: int) -> Optional[models.Post]:
    """Get post by ID with author and counts"""
    result = await db.execute(
        select(models.Post)
        .options(selectinload(models.Post.author))
        .where(models.Post.id == post_id)
    )
    post = result.scalar_one_or_none()

    if post:

        likes_count = await db.execute(
            select(func.count(models.Like.id)).where(models.Like.post_id == post.id)
        )
        post.likes_count = likes_count.scalar()

        comments_count = await db.execute(
            select(func.count(models.Comment.id)).where(models.Comment.post_id == post.id)
        )
        post.comments_count = comments_count.scalar()

    return post


async def update_post(db: AsyncSession, post_id: int, post_update: schemas.PostUpdate, user_id: int) -> Optional[
    models.Post]:
    """Update post (only by owner)"""
    result = await db.execute(
        select(models.Post).where(models.Post.id == post_id, models.Post.user_id == user_id)
    )
    db_post = result.scalar_one_or_none()

    if not db_post:
        return None

    update_data = post_update.model_dump(exclude_unset=True)

    if update_data:
        await db.execute(
            update(models.Post)
            .where(models.Post.id == post_id)
            .values(**update_data)
        )
        await db.commit()
        await db.refresh(db_post)

    return db_post


async def delete_post(db: AsyncSession, post_id: int, user_id: int) -> bool:
    """Delete post (only by owner)"""
    result = await db.execute(
        select(models.Post).where(models.Post.id == post_id, models.Post.user_id == user_id)
    )
    db_post = result.scalar_one_or_none()

    if not db_post:
        return False

    await db.delete(db_post)
    await db.commit()
    return True