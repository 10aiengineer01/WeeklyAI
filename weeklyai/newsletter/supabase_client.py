import os
from functools import lru_cache
from supabase import Client, create_client


@lru_cache(maxsize=1)
def get_client() -> Client:
    """Return a cached Supabase client using env credentials."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("Supabase credentials not configured")
    return create_client(url, key)
