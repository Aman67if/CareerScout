from pydantic import ValidationError
from urllib.parse import urlparse, quote_plus
from src.schemas.job_search_schemas import JobSearch
from src.services.web_scraper_service import scrape_search_results
from src.app.config import SEARCH_ENGINE_BASE_URL, SCRAPE_MAX_RESULTS

# Internal helper function for building X-Ray Queries
def _build_xray_query(job: JobSearch) -> str:
    job_url = job.url

    if "://" not in job_url:
        job_url = f"https://{job_url}"

    parsed_url = urlparse(job_url)

    if not parsed_url.netloc:
        raise ValueError(f"Invalid URL: {job.url}")

    job_url = f"site:{parsed_url.netloc + parsed_url.path}".rstrip("/")

    def list_group(items: list[str]) -> str:
        quoted = []
        for item in items:
            quoted.append(f'"{item}"')

        if len(quoted) == 1:
            return quoted[0]
        
        else:
            return f"({' OR '.join(quoted)})"

    parts = [job_url, list_group(job.role), list_group(job.experience), list_group(job.location)]
    result = " ".join(parts)
    return result
    

async def job_search_tool(
    url: str,
    role: list[str],
    experience: list[str],
    location: list[str],
    posted: str,
):
    """
    Search for job listings on DuckDuckGo using an X-Ray (site:) query.

    Args:
        url: Target job board domain or URL path without query params (e.g. 'linkedin.com/jobs/view', 'jobs.lever.co', or 'job-boards.greenhouse.io').
        role: List of one or more job title keywords to match with OR (e.g. ['python developer', 'backend engineer']).
        experience: List of one or more experience phrases to match with OR (e.g. ['2+ years', '1 year', 'entry level']).
        location: List of one or more city, country, or work-mode keywords to match with OR (e.g. ['bangalore', 'india', 'remote']).
        posted: Recency filter code; must be exactly one of 'd' (past day), 'w' (past week), or 'm' (past month).
    """
    try:
        job = JobSearch(
            url=url,
            role=role,
            experience=experience,
            location=location,
            posted=posted,
        )
    except ValidationError as error:
        return f"Invalid arguments: {error}"

    x_ray_query = _build_xray_query(job)
    encoded_query = quote_plus(x_ray_query)
    if not SEARCH_ENGINE_BASE_URL:
        raise RuntimeError("Search Engine's URL is not defined")
    search_url = f"{SEARCH_ENGINE_BASE_URL}?q={encoded_query}&df={job.posted}"

    res = await scrape_search_results(search_url, int(SCRAPE_MAX_RESULTS or 8))

    if not res:
        return f"No results found for query: {x_ray_query}"
    else:
        return res


    

        

    
    
    
    
