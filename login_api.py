from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi_jwt_auth import AuthJWT
from pydantic import BaseModel, EmailStr, BaseSettings
import bcrypt
from pymongo import MongoClient
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv
import boto3
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient
from civil_law import app

client = TestClient(app)


# Load environment variables (e.g., MongoDB URI, JWT secret)
load_dotenv()


aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_region = os.getenv("AWS_REGION")

# Example: Bedrock client (if needed in the future)
bedrock_client = boto3.client(
    service_name="bedrock-runtime",
    region_name=aws_region,
    aws_access_key_id=aws_access_key,
    aws_secret_access_key=aws_secret_key
)
# MongoDB setup
client = MongoClient(os.getenv("MONGO_URI", "mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin"))
db = client["chat-session"]
users_collection = db["user_login_details"]

app = FastAPI()

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OAuth2PasswordBearer: token-based security (used to retrieve the JWT token)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Configuration for JWT settings
class Settings(BaseSettings):  # Use BaseSettings to load environment variables properly
    authjwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "secret-key")

@AuthJWT.load_config
def get_config():
    return Settings()

# Pydantic model to define the structure of the response for a successful login
class Token(BaseModel):
    access_token: str
    token_type: str

# User model for registration and responses
class User(BaseModel):
    username: str
    email: EmailStr
    full_name: str | None = None
    disabled: bool | None = None

class UserInDB(User):
    hashed_password: str

# Utility function to hash a password
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# Utility function to verify password using bcrypt
def verify_password(plain_password, hashed_password):
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# Utility function to get a user from the database
def get_user_from_db(username: str):
    user = users_collection.find_one({"username": username})
    if user:
        return UserInDB(**user)

# Function to authenticate user
def authenticate_user(username: str, password: str):
    user = get_user_from_db(username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

# Registration API to register new users with email and store them in MongoDB
@app.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(username: str, password: str, email: EmailStr, full_name: str = None):
    # Check if username already exists
    if users_collection.find_one({"username": username}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email already exists
    if users_collection.find_one({"email": email}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Hash the password and store the user in MongoDB
    hashed_password = hash_password(password)
    user = {
        "username": username,
        "email": email,
        "full_name": full_name,
        "hashed_password": hashed_password,
        "disabled": False,
    }
    users_collection.insert_one(user)
    
    return {"message": "User registered successfully"}

# Login API for authentication and generating JWT token
@app.post("/login", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), Authorize: AuthJWT = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create JWT token for the authenticated user
    access_token = Authorize.create_access_token(subject=user.username)
    return {"access_token": access_token, "token_type": "bearer"}

# Protected route: Example of a route that requires authentication
@app.get("/protected")
async def protected(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    current_user = Authorize.get_jwt_subject()
    return {"message": f"Hello {current_user}, you have access to this protected route."}

# User Registration model for registration API input
class RegistrationInput(BaseModel):
    username: str
    password: str
    email: EmailStr
    full_name: str | None = None

@app.post("/register_user")
async def register_user(input: RegistrationInput):
    # Check if user exists
    if users_collection.find_one({"username": input.username}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
    
    # Check if the email is already registered
    if users_collection.find_one({"email": input.email}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
    
    # Create a hashed password
    hashed_password = hash_password(input.password)
    
    # Store user in MongoDB
    user = {
        "username": input.username,
        "email": input.email,
        "full_name": input.full_name,
        "hashed_password": hashed_password,
        "disabled": False,
    }
    users_collection.insert_one(user)
    
    return {"msg": "User registered successfully"}
