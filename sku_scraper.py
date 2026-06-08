import csv
import time
from datetime import datetime

import requests

today = datetime.today().strftime("%Y%m%d")

OUTPUT_FILE = f"sku_list_{today}.csv"
PAGE_SIZE = 100
REQUEST_DELAY = 0.5

CATEGORIES = [
    "makeup",
    "skincare",
    "fragrances",
    "gifts",
    "vitamins",
    "health",
    "hair",
    "mother-baby",
    "mens",
    "toiletries",
    "diet-nutrition",
    "household-essentials",
    "new-arrivals",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.5",
    "X-Anonymous-Consents": "[]",
    "Origin": "https://www.priceline.com.au",
    "Referer": "https://www.priceline.com.au/",
}


def get_products(session, category, page):
    url = (
        "https://api.priceline.com.au/occ/v2/priceline/products/search?"
        "fields=products(code)"
        f"&query=:relevance:allCategories:{category}"
        f"&currentPage={page}"
        f"&pageSize={PAGE_SIZE}"
        "&lang=en&curr=AUD"
    )

    response = session.get(
        url,
        headers=HEADERS,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def main():
    session = requests.Session()

    sku_set = set()
    total_products = 0

    for category in CATEGORIES:
        page = 1

        while True:
            try:
                data = get_products(session, category, page)
                products = data.get("products", [])

            except requests.RequestException as e:
                print(
                    f"Failed category={category} page={page}: {e}"
                )
                break

            for product in products:
                sku_set.add(product["code"])

            total_products += len(products)

            print(
                f"{category} | page={page} | "
                f"products={len(products)} | "
                f"unique_skus={len(sku_set)}"
            )

            if len(products) < PAGE_SIZE:
                break

            page += 1
            time.sleep(REQUEST_DELAY)

        print(f"{category} completed")

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf8",
    ) as f:
        writer = csv.writer(f)
        writer.writerow(["sku"])

        for sku in sorted(sku_set):
            writer.writerow([sku])

    print(
        f"Finished. "
        f"Total products seen: {total_products}. "
        f"Unique SKUs: {len(sku_set)}"
    )


if __name__ == "__main__":
    main()