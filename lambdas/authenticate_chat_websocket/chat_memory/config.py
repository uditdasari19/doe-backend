from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file

SECRET_KEY = os.getenv("SECRET_KEY", "your_default_secret_key")
ZEP_CLOUD_KEY = os.getenv("ZEP_CLOUD_KEY", "zep_cloud_project_key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
ACCESS_REFRESH_TOKEN_EXPIRE_DAYS = 3
