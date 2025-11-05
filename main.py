from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()

class Item(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = 0.0

class User(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None
    password: Optional[str] = None

class UserOut(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None 
    id: int
    
in_memory_db = {
    "items": {},
    "users": {}
}

@app.get("/Item/{item_id}",response_model=Item,tags=["Items"])
async def read_item(item_id: int):
    item = in_memory_db["items"].get(item_id)
    if item:
        return item
    return {"error": "Item not found"}

# 2. READ (R) - GET All Items
@app.get("/Items/", response_model=List[dict],tags=["Items"])
async def read_all_items():
    """Retrieves a list of all items and their basic details."""
    # Access items via the "items" key
    return [{"id": item_id, "name": item.name, "price": item.price} 
            for item_id, item in in_memory_db["items"].items()]

@app.post("/Item/",status_code=status.HTTP_201_CREATED,tags=["Items"])
async def create_item(item: Item):
    item_id = len(in_memory_db["items"]) + 1
    in_memory_db["items"][item_id] = item
    return {"id": item_id, **item.dict()}

@app.put("/Item/{item_id}",tags=["Items"])
async def update_item(item_id: int, item: Item):
    if item_id in in_memory_db["items"]:
        in_memory_db["items"][item_id] = item
        return {"item_id": item_id, **item.dict()}
    return {"error": "Item not found"}

@app.delete("/Item/{item_id}",tags=["Items"])
async def delete_item(item_id: int):
    if item_id in in_memory_db["items"]:
        del in_memory_db["items"][item_id]
        return {"item_id": item_id, "status": "deleted"}
    return {"error": "Item not found"}

@app.get("/User/{user_id}", response_model=UserOut,tags=["Users"])
async def read_user(user_id: int):
    user = in_memory_db["users"].get(user_id)
    if user:
        return user
    return {"error": "User not found"}



@app.post("/User/",status_code=status.HTTP_201_CREATED,tags=["Users"])
async def create_user(user: User,response_model=UserOut):
    user_id = len(in_memory_db["users"]) + 1
    in_memory_db["users"][user_id] = user
    return {"id": user_id, **user.dict()}



@app.put("/User/{user_id}",tags=["Users"])
async def update_user(user_id: int, user: User):
    if user_id in in_memory_db["users"]:
        in_memory_db["users"][user_id] = user
        return {"user_id": user_id, **user.dict()}
    return {"error": "User not found"}



@app.delete("/User/{user_id}",tags=["Users"])
async def delete_user(user_id: int):
    if user_id in in_memory_db["users"]:
        del in_memory_db["users"][user_id]
        return {"user_id": user_id, "status": "deleted"}
    return {"error": "User not found"}

