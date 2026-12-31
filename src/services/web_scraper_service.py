from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

# Internal helper function to Unwrap search-engine redirect links (e.g. DuckDuckGo's ?uddg=...) into direct job URLs.
def _normalize_link(raw_url: str) -> str:
    """Extract target HTTP/HTTPS URL from redirect query params, or return raw_url."""
    parsed_url = urlparse(raw_url).query
    param = parse_qs(parsed_url)

    for item in param.values():
        if item and item[0].startswith(("http://", "https://")):
            return item[0]
    return raw_url


async def scrape_search_results(search_url: str, max_results: int) -> list[dict[str, str]]:
    """
    Fetch DuckDuckGo HTML search results using headless Chromium.

    Args:
        search_url: Fully encoded DuckDuckGo HTML search URL (e.g. https://html.duckduckgo.com/html/?q=...).
        max_results: Maximum number of result entries to extract.

    Returns:
        List of result dictionaries, each containing 'title', 'url', and 'snippet' keys.

    Raises:
        RuntimeError: If Chromium fails to launch or the response status is >= 400.
    """
    result: list[dict[str, str]] = []

    async with async_playwright() as playwright:
        try:
            browser = await playwright.chromium.launch(headless=True)       
        except Exception as exc:
            raise RuntimeError(f"Failed to launch browser: {exc}") from exc

        try:
            page = await browser.new_page()
            res = await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)

            if res is not None and res.status >= 400:
                raise RuntimeError(f"Search blocked/failed with HTTP {res.status}")

            cards = page.locator(".result")
            count = min(await cards.count(), max_results)
            
            for i in range(count):
                card = cards.nth(i)

                link_el = card.locator(".result__a").first
                if await link_el.count() == 0:
                    continue

                title = (await link_el.inner_text()).strip()
                raw_href = await link_el.get_attribute("href") or ""
                snippet_el = card.locator(".result__snippet").first
                if await snippet_el.count() > 0:
                    snippet = (await snippet_el.inner_text()).strip()
                else:
                    snippet = ""

                clean_url = _normalize_link(raw_href)

                if title and clean_url:
                    result.append({
                        "title": title,
                        "url": clean_url,
                        "snippet": snippet,
                    })

        finally:
            await browser.close()     
        
    return result   
