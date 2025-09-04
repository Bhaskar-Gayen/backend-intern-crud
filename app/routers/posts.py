from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from ..schemas import schemas
from ..models import models
from ..database import get_db
from ..dependencies import get_current_user
from ..services.post_services import create_post, get_posts, get_post_by_id, update_post, delete_post
from ..services.like_service import get_post_likes_count
from ..services.comments_service import get_post_comments

router = APIRouter()


@router.post("/", response_model=schemas.PostResponse, status_code=status.HTTP_201_CREATED)
async def create_new_post(
        post: schemas.PostCreate,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """Create a new post - PROTECTED"""
    db_post = await create_post(db, post, current_user.id)

    # Load author relationship
    await db.refresh(db_post, ["author"])
    db_post.likes_count = 0
    db_post.comments_count = 0

    return db_post


@router.get("/", response_model=schemas.PostListResponse)
async def get_all_posts(
        skip: int = Query(0, ge=0, description="Number of posts to skip"),
        limit: int = Query(10, ge=1, le=100, description="Number of posts to return"),
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """Get all posts with pagination - PROTECTED"""
    posts, total = await get_posts(db, skip, limit)

    return schemas.PostListResponse(
        posts=posts,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{post_id}", response_model=schemas.PostResponse)
async def get_post(
        post_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """Get post by ID - PROTECTED"""
    post = await get_post_by_id(db, post_id)

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    return post


@router.put("/{post_id}", response_model=schemas.PostResponse)
async def update_post_by_id(
        post_id: int,
        post_update: schemas.PostUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """Update post """
    updated_post = await update_post(db, post_id, post_update, current_user.id)



    if not updated_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found or you don't have permission to update it"
        )


    await db.refresh(updated_post, ["author"])
    updated_post.likes_count = await get_post_likes_count(db, post_id)
    comments, count= await get_post_comments(db, post_id)
    updated_post.comments_count = count

    return updated_post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post_by_id(
        post_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """Delete post - PROTECTED (owner only)"""
    deleted = await delete_post(db, post_id, current_user.id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found or you don't have permission to delete it"
        )