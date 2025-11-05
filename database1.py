import boto3

# Replace with your actual region
DYNAMODB_REGION = 'us-east-1' 
# You can use a local DynamoDB instance for development/testing
DYNAMODB_ENDPOINT = None

# Initialize a DynamoDB resource
# Use endpoint_url only for local development/testing
dynamodb = boto3.resource(
    'dynamodb', 
    region_name=DYNAMODB_REGION,
    endpoint_url=DYNAMODB_ENDPOINT  # Remove this line for production AWS
)

# Define your table names
USERS_TABLE_NAME = 'Users'
ITEMS_TABLE_NAME = 'Items'

def get_users_table():
    """Returns the DynamoDB Users table object."""
    return dynamodb.Table(USERS_TABLE_NAME)

def get_items_table():
    """Returns the DynamoDB Items table object."""
    return dynamodb.Table(ITEMS_TABLE_NAME)

# You will need to create the tables manually in AWS or with a setup script.