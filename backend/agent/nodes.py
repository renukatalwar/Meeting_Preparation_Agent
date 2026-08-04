from services.search_service import search_company
from services.scraper import scrape
from services.gemini_service import generate_company_brief


def research_node(state):

    company = state["company"]

    search_results = search_company(company)

    website_content = ""

    if search_results:

        first_url = search_results[0].get("href")

        if first_url:
            website_content = scrape(first_url)

    brief = generate_company_brief(
        company,
        search_results,
        website_content
    )

    return {
        "company": company,
        "brief": brief
    }