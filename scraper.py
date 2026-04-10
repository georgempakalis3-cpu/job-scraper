import requests
from bs4 import BeautifulSoup
import pandas as pd


URL = "https://realpython.github.io/fake-jobs/"


def fetch_page(url: str) -> str:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text


def parse_jobs(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    job_cards = soup.find_all("div", class_="card-content")

    jobs = []

    for card in job_cards:
        title_tag = card.find("h2", class_="title")
        company_tag = card.find("h3", class_="company")
        location_tag = card.find("p", class_="location")
        date_tag = card.find("time")

        title = title_tag.get_text(strip=True) if title_tag else ""
        company = company_tag.get_text(strip=True) if company_tag else ""
        location = location_tag.get_text(strip=True) if location_tag else ""
        date_posted = date_tag.get_text(strip=True) if date_tag else ""

        jobs.append({
            "Title": title,
            "Company": company,
            "Location": location,
            "Date Posted": date_posted,
        })

    return jobs


def save_to_files(jobs: list[dict]) -> None:
    df = pd.DataFrame(jobs)
    df.to_csv("jobs.csv", index=False, encoding="utf-8-sig")
    df.to_excel("jobs.xlsx", index=False)


def main():
    html = fetch_page(URL)
    jobs = parse_jobs(html)

    if not jobs:
        print("No jobs found.")
        return

    save_to_files(jobs)
    print(f"Saved {len(jobs)} jobs to jobs.csv and jobs.xlsx")


if __name__ == "__main__":
    main()