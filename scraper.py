import argparse
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup


BASE_URL = "https://realpython.github.io/fake-jobs/"


def fetch_page(url: str) -> str:
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching page: {e}")
        return ""


def parse_jobs(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    job_cards = soup.find_all("div", class_="card-content")

    jobs = []

    for card in job_cards:
        title_tag = card.find("h2", class_="title")
        company_tag = card.find("h3", class_="company")
        location_tag = card.find("p", class_="location")
        date_tag = card.find("time")

        apply_link = ""
        parent_card = card.parent
        if parent_card:
            link_tag = parent_card.find("a", string="Apply")
            if link_tag and link_tag.has_attr("href"):
                apply_link = link_tag["href"]

        jobs.append(
            {
                "Title": title_tag.get_text(strip=True) if title_tag else "",
                "Company": company_tag.get_text(strip=True) if company_tag else "",
                "Location": location_tag.get_text(strip=True) if location_tag else "",
                "Date Posted": date_tag.get_text(strip=True) if date_tag else "",
                "Apply Link": apply_link,
            }
        )

    return jobs


def filter_jobs(jobs: list[dict], keyword: str | None = None, location: str | None = None) -> list[dict]:
    filtered = jobs

    if keyword:
        keyword_lower = keyword.lower()
        filtered = [
            job for job in filtered
            if keyword_lower in job["Title"].lower()
            or keyword_lower in job["Company"].lower()
        ]

    if location:
        location_lower = location.lower()
        filtered = [
            job for job in filtered
            if location_lower in job["Location"].lower()
        ]

    return filtered


def remove_duplicates(jobs: list[dict]) -> list[dict]:
    seen = set()
    unique_jobs = []

    for job in jobs:
        key = (
            job["Title"],
            job["Company"],
            job["Location"],
            job["Date Posted"],
            job["Apply Link"],
        )
        if key not in seen:
            seen.add(key)
            unique_jobs.append(job)

    return unique_jobs


def save_jobs(jobs: list[dict], output_name: str) -> None:
    df = pd.DataFrame(jobs)

    if df.empty:
        print("No data to save.")
        return

    output_base = Path(output_name)
    csv_file = output_base.with_suffix(".csv")
    xlsx_file = output_base.with_suffix(".xlsx")

    df.to_csv(csv_file, index=False, encoding="utf-8-sig")
    df.to_excel(xlsx_file, index=False)

    print(f"Saved {len(jobs)} jobs to {csv_file} and {xlsx_file}")


def scrape_multiple_pages(pages: int, delay: float) -> list[dict]:
    all_jobs = []

    for page_num in range(1, pages + 1):
        # Το συγκεκριμένο site είναι demo και δεν έχει αληθινό pagination.
        # Εδώ κρατάμε τη λογική pagination σαν αρχιτεκτονική για real-world sites.
        url = BASE_URL
        print(f"Scraping page {page_num}: {url}")

        html = fetch_page(url)
        if not html:
            print(f"Skipping page {page_num} due to fetch error.")
            continue

        jobs = parse_jobs(html)
        all_jobs.extend(jobs)

        if page_num < pages:
            time.sleep(delay)

    return all_jobs


def parse_args():
    parser = argparse.ArgumentParser(description="Advanced job scraper")
    parser.add_argument("--keyword", type=str, help="Filter jobs by keyword")
    parser.add_argument("--location", type=str, help="Filter jobs by location")
    parser.add_argument("--pages", type=int, default=1, help="Number of pages to scrape")
    parser.add_argument("--delay", type=float, default=1.0, help="Delay between requests in seconds")
    parser.add_argument("--output", type=str, default="jobs", help="Output filename without extension")
    return parser.parse_args()


def main():
    args = parse_args()

    if args.pages < 1:
        print("Pages must be at least 1.")
        return

    all_jobs = scrape_multiple_pages(args.pages, args.delay)
    all_jobs = remove_duplicates(all_jobs)
    filtered_jobs = filter_jobs(all_jobs, keyword=args.keyword, location=args.location)

    if not filtered_jobs:
        print("No jobs found after filtering.")
        return

    save_jobs(filtered_jobs, args.output)


if __name__ == "__main__":
    main()