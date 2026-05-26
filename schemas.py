from pydantic import BaseModel,Field,ConfigDict,EmailStr
from datetime import datetime

class UserBase(BaseModel):
    username:str=Field(min_length=1,max_length=50)
    email:EmailStr=Field(max_length=200)

class UserCreate(UserBase):
    password:str=Field(min_length=8)

class UserPublic(BaseModel):   
    model_config=ConfigDict(from_attributes=True)
    username:str
    id:int
    image_file:str|None
    image_path:str


class UserPrivate(UserPublic):
    email:EmailStr 
    

class UserUpdate(BaseModel):
    username:str|None=Field(min_length=1,max_length=50,default=None)
    email:EmailStr|None=Field(max_length=200,default=None)
    #image_file:str|None=Field(default=None)

class Token(BaseModel):
    access_token:str
    token_type:str


class PostBase(BaseModel):
    title:str=Field(min_length=5,max_length=500)
    content:str=Field(min_length=5,max_length=5000)
   

class PostCreate(PostBase):
    pass
class PostUpdate(BaseModel):
    title:str|None=Field(min_length=5,max_length=500,default=None)
    content:str|None=Field(min_length=5,max_length=500,default=None)
    


class PostResponse(PostBase):
    model_config=ConfigDict(from_attributes=True)

    id:int
    user_id:int
    date_posted:datetime
    author:UserPublic

class PaginatedPostResponse(BaseModel):
    posts:list[PostResponse]
    total:int
    limit:int
    skip:int
    has_more:bool


class ForgotPasswordRequest(BaseModel):
    email:EmailStr=Field(max_length=120)

class ResetPasswordRequest(BaseModel):
    token:str
    new_password:str=Field(min_length=8)

class ChangePasswordRequest(BaseModel):
    current_password:str
    new_password:str=Field(min_length=8)
