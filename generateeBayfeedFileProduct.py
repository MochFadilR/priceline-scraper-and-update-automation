import ast
import csv
from datetime import date

# =============================================================================
# CONFIG
# =============================================================================

today = date.today().strftime("%Y%m%d")

INPUT_FILE = "priceline-product_list.csv"
TEMPLATE_FILE = "product-template.csv"
OUTPUT_FILE = f"marketplace_feed_{today}.csv"

SKU_PREFIX = "PL_"

PRICE_MULTIPLIER = 1.3
NON_ONE_PASS_SURCHARGE = 10

MAX_STOCK = 3

DEFAULT_CATEGORY_ID = 88433

STORE_TEMPLATE_FILE = "store_template.html"

COMMON_CATEGORIES = {
    "Apparel",
    "Battery and Lighters",
    "Books and Stationery",
    "Cleaning",
    "Personal Care",
    "General Merchandise",
    "Grocery and Confectionery",
    "Household",
    "Perfume and Cologne",
    "Personal Hygiene",
    "Pet",
}

# =============================================================================
# EBAY TEMPLATE COLUMN INDEXES
# =============================================================================

COL_SKU = 0
COL_LOCALE = 1

COL_TITLE = 13
COL_DESCRIPTION = 15

COL_IMAGE_START = 18
COL_IMAGE_END = 30

COL_BRAND_NAME = 34
COL_ITEM_SPEC_NAME_1 = 36
COL_ITEM_SPEC_VALUE_1 = 37

COL_ITEM_SPEC_NAME_2 = 38
COL_ITEM_SPEC_VALUE_2 = 39

COL_ITEM_SPEC_NAME_3 = 40
COL_ITEM_SPEC_VALUE_3 = 41

COL_CONDITION = 86

COL_WEIGHT_UNIT = 88
COL_LENGTH = 89
COL_WIDTH = 90
COL_HEIGHT = 91
COL_WEIGHT = 92

COL_RESERVED = 93

COL_STOCK = 95
COL_SITE = 96
COL_CATEGORY = 97

COL_POSTAGE = 98
COL_PAYMENT = 99
COL_RETURN_POLICY = 100

COL_PRICE = 101

COL_HTML_TEMPLATE = 141
COL_PRIMARY_IMAGE = 142

# =============================================================================
# HELPERS
# =============================================================================

def load_template_header(template_file):
    with open(template_file, encoding="utf8", errors="ignore") as f:
        reader = csv.reader(f)

        for row in reader:
            if row and row[0] == "SKU":
                return row

    raise Exception("Template header not found")


def parse_boolean(value):
    return str(value).strip().lower() == "true"


def build_description(description, more_info, instructions):
    parts = []

    if description:
        parts.append(description)

    if more_info:
        parts.append(more_info)

    if instructions:
        parts.append(instructions)

    return "\n\n".join(parts)


def fill_images(row, images):
    if not images:
        return

    image_count = len(images)

    image_index = 0

    for col in range(COL_IMAGE_START, COL_IMAGE_END):
        row[col] = images[image_index]

        image_index += 1

        if image_index >= image_count:
            image_index = 0


# =============================================================================
# MAIN
# =============================================================================

template_header = load_template_header(TEMPLATE_FILE)

rows = [template_header]

with open(INPUT_FILE, encoding="utf8", errors="ignore") as f:
    reader = csv.reader(f)

    next(reader)

    product_count = 0

    for line in reader:

        if not line[0] or not line[4]:
            continue

        try:
            sku = SKU_PREFIX + line[0]

            price = round(float(line[4]) * PRICE_MULTIPLIER, 2)

            stock = min(int(line[2]), MAX_STOCK)

            if stock <= 0:
                continue

            is_one_pass = parse_boolean(line[5])

            if not is_one_pass:
                price += NON_ONE_PASS_SURCHARGE

            title = line[1]
            brand = line[7]

            description = build_description(
                line[6],
                line[10],
                line[11],
            )

            images = ast.literal_eval(line[8])

            breadcrumbs = line[9].split("/")

            category_name = breadcrumbs[0]
            last_breadcrumb = breadcrumbs[-1]

            if category_name not in COMMON_CATEGORIES:
                category_name = "General Merchandise"

            category_id = DEFAULT_CATEGORY_ID

            row = [""] * len(template_header)

            row[COL_SKU] = sku
            row[COL_LOCALE] = "en_AU"

            row[COL_TITLE] = title
            row[COL_DESCRIPTION] = description

            fill_images(row, images)

            row[30] = "Does not apply"
            row[31] = "Does not apply"
            row[32] = "Does not apply"
            row[33] = "Does not apply"

            row[COL_BRAND_NAME] = (
                brand if brand else "Does not apply"
            )

            row[COL_ITEM_SPEC_NAME_1] = "Brand"
            row[COL_ITEM_SPEC_VALUE_1] = (
                brand if brand else "Does not apply"
            )

            row[COL_ITEM_SPEC_NAME_2] = "MPN"
            row[COL_ITEM_SPEC_VALUE_2] = "Does not apply"

            row[COL_ITEM_SPEC_NAME_3] = "Type"
            row[COL_ITEM_SPEC_VALUE_3] = last_breadcrumb

            row[COL_CONDITION] = "NEW"

            row[COL_WEIGHT_UNIT] = "Metric"
            row[COL_LENGTH] = "30"
            row[COL_WIDTH] = "30"
            row[COL_HEIGHT] = "30"
            row[COL_WEIGHT] = "1"

            row[COL_RESERVED] = "0"

            row[COL_STOCK] = stock
            row[COL_SITE] = "EBAY_AU"
            row[COL_CATEGORY] = category_id

            row[COL_POSTAGE] = "FREE POSTAGE NO EXPRESS"
            row[COL_PAYMENT] = "PAYMENT DEFAULT"

            row[COL_RETURN_POLICY] = (
                "FREE 30 DAYS, SELLER, NO INTERNATIONAL"
            )

            row[COL_PRICE] = price

            row[COL_HTML_TEMPLATE] = STORE_TEMPLATE_FILE

            if images:
                row[COL_PRIMARY_IMAGE] = f"URL1={images[0]}"

            rows.append(row)

            product_count += 1

        except Exception as e:
            print(f"Error processing SKU {line[0]}: {e}")

print(f"Products processed: {product_count}")

with open(
    OUTPUT_FILE,
    "w",
    newline="",
    encoding="utf8",
    errors="ignore",
) as f:
    writer = csv.writer(f)
    writer.writerows(rows)

print(f"Feed generated: {OUTPUT_FILE}")