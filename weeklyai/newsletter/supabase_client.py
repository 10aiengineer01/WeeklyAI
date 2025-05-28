import os
from functools import lru_cache

from dotenv import find_dotenv, load_dotenv
from supabase import Client, create_client

# Load environment variables from a .env file if present. This allows
# local development without manually exporting credentials.
load_dotenv(find_dotenv())


@lru_cache(maxsize=1)
def get_client() -> Client:
    """Return a cached Supabase client using env credentials."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("Supabase credentials not configured")
    return create_client(url, key)
