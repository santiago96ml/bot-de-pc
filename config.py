import os

# Try to load from .env file manually if python-dotenv is not available
# This ensures it works with standard library only initially
env_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value.strip('"').strip("'")

LI_AT_COOKIE = os.environ.get("LI_AT_COOKIE")

if not LI_AT_COOKIE:
    print("Warning: LI_AT_COOKIE not found in environment variables.")
