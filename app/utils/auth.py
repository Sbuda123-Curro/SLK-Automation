import secrets

def create_api_key() -> str:
    """Generate a secure random API key."""
    return secrets.token_urlsafe(32)