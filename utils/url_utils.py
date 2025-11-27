from urllib.parse import urlparse, urljoin, quote, unquote
import re
from typing import Optional

def normalize_url(url: str) -> str:
    """Normalize URL (remove trailing slash, lowercase domain)"""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    path = parsed.path.rstrip('/')
    if not path:
        path = '/'
    return f"{parsed.scheme}://{domain}{path}"

def get_domain(url: str) -> str:
    """Extract domain from URL"""
    parsed = urlparse(url)
    return parsed.netloc

def is_internal_link(url: str, base_domain: str) -> bool:
    """Check if URL is internal (same domain)"""
    parsed = urlparse(url)
    if not parsed.netloc:
        return True
    return parsed.netloc == base_domain or parsed.netloc.endswith(f'.{base_domain}')

def make_absolute_url(url: str, base_url: str) -> str:
    """Convert relative URL to absolute"""
    return urljoin(base_url, url)

def extract_path(url: str) -> str:
    """Extract path from URL"""
    parsed = urlparse(url)
    return parsed.path

def is_valid_url(url: str) -> bool:
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def url_to_filename(url: str) -> str:
    """Convert URL to safe filename"""
    parsed = urlparse(url)
    filename = f"{parsed.netloc}{parsed.path}".replace('/', '_')
    return re.sub(r'[^a-zA-Z0-9_-]', '', filename)
