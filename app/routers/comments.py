from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from ..schemas import schemas
from ..models import models
from ..database import get_db
from ..dependencies import get_current_user
from ..services import post_services, comments_service

router = APIRouter(prefix="/api/posts", tags=["comments"])


@router.post("/{post_id}/comments", response_model=schemas.CommentResponse, status_code=status.HTTP_201_CREATED)
async def add_comment(
        post_id: int,
        comment: schemas.CommentCreate,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """Add comment to a post - PROTECTED"""
    post = await post_services.get_post_by_id(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )


    db_comment = await comments_service.create_comment(db, comment, post_id, current_user.id)


    await db.refresh(db_comment, ["author"])

    return db_comment


@router.get("/{post_id}/comments", response_model=schemas.CommentListResponse)
async def get_post_comments(
        post_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """Get all comments for a post - PROTECTED"""

    post = await post_services.get_post_by_id(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )


    comments, total = await comments_service.get_post_comments(db, post_id)

    return schemas.CommentListResponse(
        comments=comments,
        total=total,
        post_id=post_id
    )