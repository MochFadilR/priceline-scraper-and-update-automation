import json
import os
import time
from base64 import b64encode

import requests
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# CONFIG
# =============================================================================

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
EBAY_REFRESH_TOKEN = os.getenv("EBAY_REFRESH_TOKEN")

PRICE_MULTIPLIER = 1.2
NON_ONE_PASS_SURCHARGE = 14

MAX_STOCK = 3

INVENTORY_PAGE_SIZE = 200

PRICELINE_API_TEMPLATE = (
    "https://api.priceline.com.au/occ/v2/priceline/products/{sku}"
    "?fields=code,maxOrderQuantity,ageRestricted,dinkus(FULL),"
    "discountedPrice(FULL),sisterClubPrice(FULL),stock(DEFAULT),"
    "metaDescription,brandName,scheduleMedicine3,name,summary,"
    "price(formattedValue,DEFAULT),images(galleryIndex,FULL),"
    "baseProduct,instructions,pillData(FULL),onePassPrice(FULL),"
    "promotionName,isCustomerEligibleForPromotion,tierPromotion,"
    "frame,user(FULL),DEFAULT,averageRating,classifications,"
    "manufacturer,numberOfReviews,categories(FULL),baseOptions,"
    "variantOptions,variantType,description,disclaimer,"
    "apiProductTab,whatitdoes,pdfDocs,whatelseyouneedtoknow,"
    "ingredients,warnings,colorVariants(FULL),mandatoryStatement,"
    "availableForPickup,url,priceRange,multidimensional,tags,"
    "dosageForm&lang=en&curr=AUD"
)

# =============================================================================
# HELPERS
# =============================================================================

def safe_get(data, *keys, default=None):
    current = data

    for key in keys:
        if not isinstance(current, dict):
            return default

        current = current.get(key)

        if current is None:
            return default

    return current


def get_ebay_access_token(session):
    url = "https://api.ebay.com/identity/v1/oauth2/token"

    auth = b64encode(
        f"{CLIENT_ID}:{CLIENT_SECRET}".encode()
    ).decode()

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Basic {auth}",
    }

    payload = {
        "grant_type": "refresh_token",
        "refresh_token": EBAY_REFRESH_TOKEN,
        "scope": "https://api.ebay.com/oauth/api_scope/sell.inventory",
    }

    response = session.post(
        url,
        headers=headers,
        data=payload,
        timeout=30,
    )

    response.raise_for_status()

    data = response.json()

    print("eBay access token acquired")

    return data["access_token"]


def get_offer_id(session, access_token, sku):
    try:
        response = session.get(
            f"https://api.ebay.com/sell/inventory/v1/offer?sku={sku}",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

        return data["offers"][0]["offerId"]

    except Exception:
        return None


def fetch_priceline_product(session, sku):
    original_sku = sku.split("_")[-1]

    response = session.get(
        PRICELINE_API_TEMPLATE.format(
            sku=original_sku
        ),
        timeout=(10, 20),
    )

    response.raise_for_status()

    return response.json()


def calculate_price(price_value, one_pass):
    price = round(
        price_value * PRICE_MULTIPLIER,
        2,
    )

    if one_pass is False:
        price += NON_ONE_PASS_SURCHARGE

    return price


def update_inventory(
    session,
    access_token,
    sku,
    offer_id,
    stock,
    price,
):
    payload = {
        "requests": [
            {
                "offers": [
                    {
                        "availableQuantity": stock,
                        "offerId": offer_id,
                        "price": {
                            "currency": "AUD",
                            "value": price,
                        },
                    }
                ],
                "shipToLocationAvailability": {
                    "quantity": stock
                },
                "sku": sku,
            }
        ]
    }

    response = session.post(
        "https://api.ebay.com/sell/inventory/v1/bulk_update_price_quantity",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        json=payload,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def sync_sku(
    session,
    access_token,
    sku,
):
    try:
        print(f"Processing {sku}")

        data = fetch_priceline_product(
            session,
            sku,
        )

        price_value = safe_get(
            data,
            "price",
            "value",
        )

        stock_level = safe_get(
            data,
            "stock",
            "stockLevel",
        )

        one_pass = safe_get(
            data,
            "onePassFreeDeliveryEligible",
        )

        if price_value is None or stock_level is None:
            print(
                f"Missing price/stock for {sku}"
            )
            return

        price = calculate_price(
            price_value,
            one_pass,
        )

        stock = min(
            int(stock_level),
            MAX_STOCK,
        )

        offer_id = get_offer_id(
            session,
            access_token,
            sku,
        )

        if not offer_id:
            print(
                f"No offer found for {sku}"
            )
            return

        update_inventory(
            session,
            access_token,
            sku,
            offer_id,
            stock,
            price,
        )

        print(
            f"Updated {sku} | Stock={stock} | Price={price}"
        )

        time.sleep(0.2)

    except Exception as e:
        print(
            f"Error syncing {sku}: {e}"
        )


def get_inventory_skus(
    session,
    access_token,
):
    skus = []

    offset = 0

    while True:
        url = (
            "https://api.ebay.com/"
            "sell/inventory/v1/inventory_item"
            f"?limit={INVENTORY_PAGE_SIZE}"
            f"&offset={offset}"
        )

        response = session.get(
            url,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

        inventory_items = data.get(
            "inventoryItems",
            []
        )

        for item in inventory_items:
            skus.append(item["sku"])

        print(
            f"Retrieved {len(inventory_items)} SKUs"
        )

        if len(inventory_items) < INVENTORY_PAGE_SIZE:
            break

        offset += INVENTORY_PAGE_SIZE

    return skus


def main():
    session = requests.Session()

    access_token = get_ebay_access_token(
        session
    )

    skus = get_inventory_skus(
        session,
        access_token,
    )

    print(
        f"Total SKUs found: {len(skus)}"
    )

    for sku in skus:
        if sku.startswith("PL_"):
            sync_sku(
                session,
                access_token,
                sku,
            )


if __name__ == "__main__":
    main()