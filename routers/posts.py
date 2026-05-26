from fastapi import HTTPException,status,Depends,APIRouter,Query
from typing import Annotated
from sqlalchemy import select,func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from schemas import PostCreate,PostResponse,PostUpdate,PaginatedPostResponse
from database import get_db
import models
from auth import CurrentUser
from config import settings

router= APIRouter()

@router.post("",response_model=PostResponse,status_code=status.HTTP_201_CREATED)
async def create_post(post:PostCreate,current_user:CurrentUser,db:Annotated[AsyncSession,Depends(get_db)]):
    
    new_post=models.Post(
        title=post.title,
        content=post.content,
        user_id=current_user.id
        
    )
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post,attribute_names=["author"])
    return new_post

@router.put("/{post_id}",response_model=PostResponse)
async def post_update_full(post_id:int,post_data:PostCreate,current_user:CurrentUser,db:Annotated[AsyncSession,Depends(get_db)]):
    result=await db.execute(
        select(models.Post).where(models.Post.id==post_id)

    )
    post=result.scalars().first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Post not found")
    if post.id !=current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this post",
        )
    post.title=post_data.title
    post.content=post_data.content
    

    await db.commit()
    await db.refresh(post,attribute_names=["author"])
    return post

@router.patch("",response_model=PostResponse)
async def updata_post_partial(post_id:int,post_data:PostUpdate,current_user: CurrentUser,db:Annotated[AsyncSession,Depends(get_db)]):
    result=await db.execute(
        select(models.Post).where(models.Post.id==post_id)
    )
    post=result.scalars().first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Post not found")
    if post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this post",
        )
    updated_post=post_data.model_dump(exclude_unset=True)
    for field,value in updated_post.items():
        setattr(post,field,value)
    await db.commit()
    await db.refresh(post,attribute_names=["author"])
    return post
@router.delete("",status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(post_id:int,current_user: CurrentUser,db:Annotated[AsyncSession,Depends(get_db)]):
    result=await db.execute(
        select(models.Post).where(models.Post.id==post_id)
    )
    post=result.scalars().first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="post not found")
    if post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this post",
        )
    await db.delete(post)
    await db.commit()




@router.get("",response_model=PaginatedPostResponse)
async def get_all_posts(db:Annotated[AsyncSession,Depends(get_db)],
                        skip:Annotated[int,Query(ge=0)]=0,
                        limit:Annotated[int,Query(ge=1,le=100)]=settings.post_per_page):
    count_result= await db.execute( select (func.count()).select_from(models.Post))
    total= count_result.scalar() or 0

    result=await db.execute(select(models.Post).order_by(models.Post.date_posted.desc())
                            .offset(skip).limit(limit)
                            .options(selectinload(models.Post.author)
                                                                                                 ))
    posts=result.scalars().all()
    has_more= len(posts)+skip<total
    return PaginatedPostResponse(
        posts=[PostResponse.model_validate(post) for post in posts],
        total=total,
        skip=skip,
        limit=limit,
        has_more=has_more
    )




@router.get("/{post_id}",response_model=PostResponse)
async def get_post(post_id:int,db:Annotated[AsyncSession,Depends(get_db)]):
    result=await db.execute(
        select(models.Post)
        .options(selectinload(models.Post.author))
        .where(models.Post.id==post_id)
        )
   
    post=result.scalars().first()
    if post:
        return post
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Post not found ")
