"""
Supabase client — singleton connection to Supabase PostgreSQL.
Gracefully handles missing credentials (backend falls back to JSON).
"""

from typing import Optional
from config import get_settings

# Supabase client singleton
_supabase_client = None
_connection_tested = False
_connection_ok = False


def _create_client():
    """Create a Supabase client from environment variables."""
    global _supabase_client, _connection_tested, _connection_ok

    settings = get_settings()

    if not settings.supabase_configured:
        print("⚠ Supabase not configured (SUPABASE_URL / SUPABASE_KEY missing). Using JSON fallback.")
        _connection_tested = True
        _connection_ok = False
        return None

    try:
        from supabase import create_client, Client
        client: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        _supabase_client = client
        _connection_tested = True
        _connection_ok = True
        print(f"✓ Connected to Supabase: {settings.SUPABASE_URL}")
        return client
    except Exception as e:
        print(f"⚠ Supabase connection failed: {e}. Using JSON fallback.")
        _connection_tested = True
        _connection_ok = False
        return None


def get_supabase():
    """
    Return the Supabase client singleton.
    Returns None if Supabase is not configured or connection failed.
    """
    global _supabase_client, _connection_tested

    if not _connection_tested:
        _create_client()

    return _supabase_client


def is_connected() -> bool:
    """Check if Supabase is available."""
    global _connection_tested, _connection_ok

    if not _connection_tested:
        _create_client()

    return _connection_ok


def reset_connection():
    """Force re-initialization of the Supabase client."""
    global _supabase_client, _connection_tested, _connection_ok
    _supabase_client = None
    _connection_tested = False
    _connection_ok = False
