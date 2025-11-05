from pydantic import BaseModel
from typing import Optional
from decimal import Decimal

# --- Item Schemas ---

class ItemBase(BaseModel):
    # Owner ID must be a string (UUID) to link to the DynamoDB User ID
    owner_id: str
    name: str
    description: Optional[str] = None
    price: Decimal

class ItemCreate(ItemBase):
    pass

class ItemUpdate(ItemBase):
    # Allow updates to be partial (optional fields)
    owner_id: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None

class Item(ItemBase):
    # DynamoDB ID will be a string (UUID)
    id: str
    
    class Config:
        from_attributes = True # Was orm_mode=True in older Pydantic

# --- User Schemas ---

class UserBase(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None

class UserCreate(UserBase):
    # We still take a plain password for creation
    password: str

class UserUpdate(UserBase):
    # Allow updates to be partial (optional fields)
    username: Optional[str] = None
    email: Optional[str] = None
    full_name: Optional[str] = None
    # Allow updating the password
    password: Optional[str] = None 

class User(UserBase):
    # DynamoDB ID will be a string (UUID)
    id: str
    is_active: bool = True
    # The stored field in the database, even if not exposed in responses
    hashed_password: str
    
    class Config:
        from_attributes = True