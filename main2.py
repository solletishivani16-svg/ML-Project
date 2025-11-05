from fastapi import FastAPI, status, HTTPException, Depends
from typing import Optional, List, Dict, Any
from uuid import uuid4 # Used for generating unique IDs

# --- DynamoDB Integration ---
# Import the functions that return Boto3 Table objects
from database1 import get_users_table, get_items_table 
# Removed: from sqlalchemy.orm import Session
# Removed: from database import get_db, engine
# Removed: import models 

import schemas1

# IMPORTANT: Remove this line, as it's SQLAlchemy specific:
# models.Base.metadata.create_all(bind=engine) 

app = FastAPI(title="Item and User Management API (DynamoDB)")

# --- DynamoDB Dependency Function (Replaces get_db) ---
# We use Depends() to inject the DynamoDB table objects directly
def get_users_dynamo_table():
    """Dependency to get the DynamoDB Users table."""
    return get_users_table()

def get_items_dynamo_table():
    """Dependency to get the DynamoDB Items table."""
    return get_items_table()

# --- ITEMS ENDPOINTS ---

@app.get("/Item/{item_id}", response_model=schemas1.Item, tags=["Items"])
async def read_item(item_id: str, items_table: Any = Depends(get_items_dynamo_table)):
    # DynamoDB uses get_item with the Primary Key
    response = items_table.get_item(
        Key={'id': item_id} # Assuming 'id' is the Partition Key
    )
    item = response.get('Item')
    
    if item:
        # Item is a Python dictionary, which Pydantic can validate
        return item
    raise HTTPException(status_code=404, detail="Item not found")

@app.get("/Items/", response_model=List[schemas1.Item], tags=["Items"])
async def read_all_items(items_table: Any = Depends(get_items_dynamo_table)):
    # WARNING: 'scan' is inefficient for large tables. Use 'query' with GSIs/Indexes for production.
    response = items_table.scan()
    items = response.get('Items', [])
    return items

@app.post("/Item/", status_code=status.HTTP_201_CREATED, tags=["Items"])
async def create_item(item: schemas1.ItemCreate, items_table: Any = Depends(get_items_dynamo_table)):
    # Convert Pydantic model to dict, add a unique ID
    item_data: Dict[str, Any] = item.model_dump()
    item_data['id'] = str(uuid4())
    
    # In DynamoDB, owner_id must be a string to match the user id type
    if item_data.get('owner_id') is not None:
         item_data['owner_id'] = str(item_data['owner_id']) # Ensure consistency
         
    items_table.put_item(Item=item_data)
    
    # Return the created item data
    return item_data

@app.put("/Item/{item_id}", tags=["Items"])
async def update_item(item_id: str, item: schemas1.ItemUpdate, items_table: Any = Depends(get_items_dynamo_table)):
    # DynamoDB requires specifying which attributes to update
    update_expression = "SET "
    expression_attribute_values = {}
    
    # Build the update expression dynamically from the Pydantic model
    for key, value in item.model_dump(exclude_unset=True).items():
        if key != 'id': # 'id' is the key and cannot be updated
            # Convert owner_id to string if present
            if key == 'owner_id' and value is not None:
                value = str(value)
            
            update_expression += f"#{key} = :{key}, "
            expression_attribute_values[f":{key}"] = value

    if not expression_attribute_values:
        return read_item(item_id, items_table) # No update needed

    # Remove trailing ", "
    update_expression = update_expression.rstrip(", ")

    # Use ExpressionAttributeNames to allow keys that might conflict with reserved words (e.g., 'name')
    expression_attribute_names = {f"#{key}": key for key in item.model_fields.keys() if key != 'id'}

    try:
        response = items_table.update_item(
            Key={'id': item_id},
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_attribute_values,
            ExpressionAttributeNames=expression_attribute_names,
            ReturnValues="ALL_NEW" # Returns the updated item
        )
        return response['Attributes']
    except Exception as e:
        # A more specific check for not found is complex in Boto3 update_item
        # Generally, it succeeds even if the item wasn't there, so we often rely on a preceding get_item or conditional check
        raise HTTPException(status_code=404, detail=f"Item not found or update failed: {e}")

@app.delete("/Item/{item_id}", tags=["Items"])
async def delete_item(item_id: str, items_table: Any = Depends(get_items_dynamo_table)):
    # Check if item exists before deleting (optional, but good practice)
    check_response = items_table.get_item(Key={'id': item_id})
    if 'Item' not in check_response:
         raise HTTPException(status_code=404, detail="Item not found")

    items_table.delete_item(Key={'id': item_id})
    return {"detail": "Item deleted"}

# --- USERS ENDPOINTS ---

@app.get("/User/{user_id}", response_model=schemas1.User, tags=["Users"])
async def read_user(user_id: str, users_table: Any = Depends(get_users_dynamo_table)):
    response = users_table.get_item(
        Key={'id': user_id}
    )
    user = response.get('Item')
    
    if user:
        return user
    raise HTTPException(status_code=404, detail="User not found")

@app.get("/Users/", response_model=List[schemas1.User], tags=["Users"])
async def read_all_users(users_table: Any = Depends(get_users_dynamo_table)):
    # WARNING: 'scan' is inefficient for large tables.
    response = users_table.scan()
    users = response.get('Items', [])
    return users

@app.post("/User/", status_code=status.HTTP_201_CREATED, tags=["Users"])
async def create_user(user: schemas1.UserCreate, users_table: Any = Depends(get_users_dynamo_table)):
    user_data: Dict[str, Any] = user.model_dump()
    
    # 1. Generate a unique string ID (required for DynamoDB)
    user_data['id'] = str(uuid4()) 
    
    # 2. Rename 'password' field to 'hashed_password' for consistency
    # (Assuming the hashing logic is omitted for this example)
    user_data['hashed_password'] = user_data.pop('password')
    
    # 3. Save to DynamoDB
    users_table.put_item(Item=user_data)
    
    # Return the created user data
    return user_data

@app.put("/User/{user_id}", tags=["Users"])
async def update_user(user_id: str, user: schemas1.UserUpdate, users_table: Any = Depends(get_users_dynamo_table)):
    update_expression = "SET "
    expression_attribute_values = {}
    expression_attribute_names = {}
    
    for key, value in user.model_dump(exclude_unset=True).items():
        if key != 'id':
            # Handle password field update
            attr_key = "hashed_password" if key == "password" else key
            
            update_expression += f"#{key} = :{key}, "
            expression_attribute_values[f":{key}"] = value
            expression_attribute_names[f"#{key}"] = attr_key

    if not expression_attribute_values:
        return read_user(user_id, users_table)

    update_expression = update_expression.rstrip(", ")

    try:
        response = users_table.update_item(
            Key={'id': user_id},
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_attribute_values,
            ExpressionAttributeNames=expression_attribute_names,
            ReturnValues="ALL_NEW"
        )
        return response['Attributes']
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"User not found or update failed: {e}")

@app.delete("/User/{user_id}", tags=["Users"])
async def delete_user(user_id: str, users_table: Any = Depends(get_users_dynamo_table)):
    check_response = users_table.get_item(Key={'id': user_id})
    if 'Item' not in check_response:
         raise HTTPException(status_code=404, detail="User not found")
         
    users_table.delete_item(Key={'id': user_id})
    return {"detail": "User deleted"}