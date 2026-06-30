from pydantic import BaseModel, EmailStr

# Input Schema
class BlogCreate(BaseModel):
    title : str
    content: str



class BlogResponse(BaseModel):
    id: int
    title: str
    content: str
    model_config = {"from_attributes": True}


# ----------------------------- 
# # User Registration Schema 
# # -----------------------------

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


# ----------------------------- 
# # User Login Schema 
# # -----------------------------

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# ----------------------------- 
# # User Response Schema 
# # -----------------------------

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    model_config = {"from_attributes": True}