from bs4 import BeautifulSoup
from typing import List, Dict, Any, Tuple
import re

def clean_html(html: str) -> str:
    """Remove scripts, styles, and clean HTML"""
    soup = BeautifulSoup(html, 'lxml')
    
    # Remove script and style tags
    for tag in soup(['script', 'style', 'noscript', 'iframe']):
        tag.decompose()
    
    # Get text
    text = soup.get_text()
    
    # Clean up whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = ' '.join(chunk for chunk in chunks if chunk)
    
    return text

def extract_title(html: str) -> str:
    """Extract page title"""
    soup = BeautifulSoup(html, 'lxml')
    title_tag = soup.find('title')
    return title_tag.get_text().strip() if title_tag else ""

def extract_meta_description(html: str) -> str:
    """Extract meta description"""
    soup = BeautifulSoup(html, 'lxml')
    meta_tag = soup.find('meta', attrs={'name': 'description'})
    return meta_tag.get('content', '').strip() if meta_tag else ""

def extract_canonical(html: str) -> str:
    """Extract canonical URL"""
    soup = BeautifulSoup(html, 'lxml')
    canonical_tag = soup.find('link', attrs={'rel': 'canonical'})
    return canonical_tag.get('href', '').strip() if canonical_tag else ""

def extract_headings(html: str) -> List[Dict[str, Any]]:
    """Extract all headings (h1-h6)"""
    soup = BeautifulSoup(html, 'lxml')
    headings = []
    for i in range(1, 7):
        for tag in soup.find_all(f'h{i}'):
            headings.append({
                'level': i,
                'text': tag.get_text().strip()
            })
    return headings

def extract_links(html: str, base_url: str) -> List[Dict[str, str]]:
    """Extract all links from HTML"""
    soup = BeautifulSoup(html, 'lxml')
    links = []
    for tag in soup.find_all('a', href=True):
        href = tag.get('href', '').strip()
        if href and not href.startswith('#') and not href.startswith('javascript:'):
            links.append({
                'href': href,
                'text': tag.get_text().strip(),
                'rel': tag.get('rel', [])
            })
    return links

def extract_images(html: str) -> List[Dict[str, str]]:
    """Extract all images from HTML"""
    soup = BeautifulSoup(html, 'lxml')
    images = []
    for tag in soup.find_all('img', src=True):
        images.append({
            'src': tag.get('src', '').strip(),
            'alt': tag.get('alt', '').strip()
        })
    return images

def check_noindex(html: str) -> bool:
    """Check if page has noindex directive"""
    soup = BeautifulSoup(html, 'lxml')
    robots_meta = soup.find('meta', attrs={'name': 'robots'})
    if robots_meta:
        content = robots_meta.get('content', '').lower()
        return 'noindex' in content
    return False

def check_nofollow(html: str) -> bool:
    """Check if page has nofollow directive"""
    soup = BeautifulSoup(html, 'lxml')
    robots_meta = soup.find('meta', attrs={'name': 'robots'})
    if robots_meta:
        content = robots_meta.get('content', '').lower()
        return 'nofollow' in content
    return False

def find_text_position(html: str, text: str) -> int:
    """Find position of text in cleaned HTML content"""
    cleaned = clean_html(html)
    return cleaned.find(text)

def inject_link_in_html(html: str, anchor_text: str, target_url: str, position: int) -> str:
    """Inject link into HTML at specified position"""
    cleaned = clean_html(html)
    if position >= len(cleaned):
        return html
    
    # Find anchor text near position
    start = max(0, position - 100)
    end = min(len(cleaned), position + 100)
    context = cleaned[start:end]
    
    if anchor_text in context:
        # Use BeautifulSoup to inject link safely
        soup = BeautifulSoup(html, 'lxml')
        # Find text nodes and replace
        for element in soup.find_all(text=re.compile(re.escape(anchor_text))):
            if anchor_text in element:
                new_tag = soup.new_tag('a', href=target_url)
                new_tag.string = anchor_text
                element.replace_with(element.replace(anchor_text, str(new_tag)))
                break
        return str(soup)
    
    return html
