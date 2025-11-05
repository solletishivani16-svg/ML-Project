from fastapi import FastAPI, status, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db,engine
from typing import Optional, List
import models, schemas
#from hashing import Hash


models.Base.metadata.create_all(bind=engine)  # Create tables

app = FastAPI(title="Item and User Management API")

@app.get("/Item/{item_id}",response_model=schemas.Item,tags=["Items"])
async def read_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item:
        return item
    raise HTTPException(status_code=404, detail="Item not found")

# 2. READ (R) - GET All Items
@app.get("/Items/", response_model=List[schemas.Item],tags=["Items"])
async def read_all_items(db: Session = Depends(get_db)):
    items = db.query(models.Item).all()
    return items

@app.post("/Item/",status_code=status.HTTP_201_CREATED,tags=["Items"])
async def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    db_item = models.Item(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@app.put("/Item/{item_id}",tags=["Items"])
async def update_item(item_id: int, item: schemas.ItemUpdate, db: Session = Depends(get_db)):
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if db_item:
        for key, value in item.dict(exclude_unset=True).items():
            setattr(db_item, key, value)
        db.commit()
        db.refresh(db_item)
        return db_item
    raise HTTPException(status_code=404, detail="Item not found")

@app.delete("/Item/{item_id}",tags=["Items"])
async def delete_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if db_item:
        db.delete(db_item)
        db.commit()
        return {"detail": "Item deleted"}
    raise HTTPException(status_code=404, detail="Item not found")

@app.get("/User/{user_id}",response_model=schemas.User,tags=["Users"])
async def read_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user:
        return user
    raise HTTPException(status_code=404, detail="User not found")

# 2. READ (R) - GET All Users
@app.get("/Users/", response_model=List[schemas.User],tags=["Users"])
async def read_all_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users    

@app.post("/User/",status_code=status.HTTP_201_CREATED,tags=["Users"])
async def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = models.User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=user.password  # In real apps, hash the password!
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.put("/User/{user_id}",tags=["Users"])
async def update_user(user_id: int, user: schemas.UserUpdate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        for key, value in user.dict(exclude_unset=True).items():
            if key == "password":
                setattr(db_user, "hashed_password", value)  # Hash in real apps
            else:
                setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
        return db_user
    raise HTTPException(status_code=404, detail="User not found")

@app.delete("/User/{user_id}",tags=["Users"])
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
        return {"detail": "User deleted"}
    raise HTTPException(status_code=404, detail="User not found")


