from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from ..schemas import schemas
from ..models import models
from ..database import get_db
from ..dependencies import get_current_user
from ..services import like_service, post_services

router = APIRouter(prefix="/api/posts", tags=["likes"])


@router.post("/{post_id}/like", response_model=schemas.LikeStatusResponse)
async def toggle_post_like(
        post_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """Toggle like on a post - PROTECTED"""
    # Check if post exists
    post = await post_services.get_post_by_id(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    # Toggle like
    is_liked, likes_count = await like_service.toggle_like(db, post_id, current_user.id)

    message = "Post liked successfully" if is_liked else "Post unliked successfully"

    return schemas.LikeStatusResponse(
        liked=is_liked,
        likes_count=likes_count,
        message=message
    )