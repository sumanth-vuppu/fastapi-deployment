from fastapi import FastAPI,Request,Depends,HTTPException,status

from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from starlette.exceptions import HTTPException as StarletteException

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi.exception_handlers import http_exception_handler

from database import engine,get_db
from routers import users,posts

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
@asynccontextmanager
async def lifespan(_app:FastAPI):
    #startup
   
    yield
    #dispose
    await engine.dispose()

app=FastAPI(lifespan=lifespan)
app.mount("/static",StaticFiles(directory="static"),name="static")
templates=Jinja2Templates(directory="templates")

app.include_router(users.router,prefix="/api/users",tags=["users"])
app.include_router(posts.router,prefix="/api/posts",tags=["posts"])


@app.get("/health")
async def health_check(db:Annotated[AsyncSession,Depends(get_db)]):
    try:
        await db.execute(
            text("SELECT 1")
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable"
        ) from exc
    return {"status":"healthy"}

'''
@app.get("/",include_in_schema=False,name="home")
@app.get("/post",include_in_schema=False,name="post")
def home(request:Request):
    return templates.TemplateResponse(request=request,name="home.html",context={"posts":posts,"title":"home"})
'''


'''
@app.get("/api/posts",response_model=list[PostResponse])
def get_posts():
    return posts


@app.get("/api/posts/{post_id}",response_model=PostResponse)
def get_posts_byId(post_id :str):
    for post in posts:
        if post.get("id")==post_id:
            return post
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Post not found")


@app.post("/api/createpost",response_model=PostResponse,status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate):
    new=5
    posts.append( {
        "id":"5",
        "title":post.title,
        "author":"new post created author",
        "content":"new content created",
        "date_created":"new date "

    })
    return {
        "id":"5",
        "title":post.title,
        "author":"new post created author",
        "content":"new content created",
        "date_created":"new date "

    }
'''

@app.exception_handler(StarletteException)
async def handle_exception(request=Request,exception=StarletteException):
    
    return await http_exception_handler(request=request,exc=exception)
