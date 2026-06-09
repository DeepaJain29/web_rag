import asyncio
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

class Crawler:

    def __init__(self, max_depth=2, max_pages=15):
        self.max_depth = max_depth
        self.max_pages = max_pages

    async def fetch(self, client, url):
        try:
            # Modern User-Agent headers to prevent basic scraping blocks
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
            }
            res = await client.get(url, headers=headers, timeout=8, follow_redirects=True)
            if res.status_code == 200:
                return res.text
            return ""
        except Exception:
            return ""

    def extract_links(self, html, base_url):
        soup = BeautifulSoup(html, "html.parser")
        links = set()
        parsed_base = urlparse(base_url)
        base_domain = parsed_base.netloc.lower()

        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if not href or href.startswith("#") or href.startswith("javascript:"):
                continue
                
            if href.startswith("/"):
                links.add(urljoin(base_url, href))
            else:
                parsed_href = urlparse(href)
                # Ensure the link belongs to the same domain (subdomains allowed or match parent domain)
                if parsed_href.netloc.lower() == base_domain or parsed_href.netloc.lower().endswith("." + base_domain):
                    links.add(href)

        return list(links)

    def prioritize_links(self, links):
        # High-value keywords indicating corporate, team, contact, or about pages
        priority_keywords = [
            "about", "team", "founder", "management", "who-we-are", "contact", 
            "info", "careers", "company", "press", "investor", "profile"
        ]
        
        # Low-value keywords we want to deprioritize (like login, terms, privacy, locations, menus)
        deprioritize_keywords = [
            "privacy", "terms", "policy", "policies", "legal", "login", "signup", 
            "signin", "cart", "checkout", "blog", "location", "city", "restaurant",
            "menu", "order", "delivery"
        ]
        
        scored_links = []
        for link in links:
            url_lower = link.lower()
            score = 0
            
            # Plus points for high-value words
            for kw in priority_keywords:
                if kw in url_lower:
                    score += 10
                    break
            
            # Minus points for low-value words
            for kw in deprioritize_keywords:
                if kw in url_lower:
                    score -= 8
                    break
                    
            # Short links (closer to root) are generally better for general info
            score -= len(link) * 0.05
            
            scored_links.append((score, link))
            
        # Sort by score descending
        scored_links.sort(key=lambda x: x[0], reverse=True)
        return [link for score, link in scored_links]

    async def crawl(self, domain):
        visited = set()
        pages = {}
        
        # Normalize domain URL (ensure it has a scheme)
        if not domain.startswith(("http://", "https://")):
            domain = "https://" + domain
            
        current_level_urls = {domain}
        
        # Use a single AsyncClient instance for connection pooling
        async with httpx.AsyncClient() as client:
            for depth in range(self.max_depth + 1):
                if not current_level_urls or len(visited) >= self.max_pages:
                    break
                
                # Filter out already visited URLs
                urls_to_fetch = list(current_level_urls - visited)
                
                # Limit total page budget
                remaining_slots = self.max_pages - len(visited)
                if len(urls_to_fetch) > remaining_slots:
                    urls_to_fetch = urls_to_fetch[:remaining_slots]
                
                if not urls_to_fetch:
                    break
                
                # Run HTTP requests in parallel for the current level
                tasks = [self.fetch(client, url) for url in urls_to_fetch]
                results = await asyncio.gather(*tasks)
                
                next_level_urls = set()
                for url, html in zip(urls_to_fetch, results):
                    visited.add(url)
                    if html:
                        pages[url] = html
                        # Extract links for next depth level
                        links = self.extract_links(html, domain)
                        prioritized = self.prioritize_links(links)
                        # To keep crawl fast, only crawl the top 5 prioritized unique links per page
                        for link in prioritized[:5]:
                            next_level_urls.add(link)
                
                current_level_urls = next_level_urls
                
        return pages