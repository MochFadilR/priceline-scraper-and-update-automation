# Priceline to eBay Automation

This project automates the process of collecting product data from Priceline Australia and synchronizing it with eBay listings.

The automation consists of four scripts:

1. `sku_scraper.py`
2. `sku_details_scraper.py`
3. `generateeBayfeedFileProduct.py`
4. `price_and_stock_update_automation.py`

---

# Workflow

```text
sku_scraper.py
        ↓
sku_list_YYYYMMDD.csv
        ↓
sku_details_scraper.py
        ↓
priceline-product_list_YYYYMMDD.csv
        ↓
generateeBayfeedFileProduct.py
        ↓
marketplace_feed_YYYYMMDD.csv
        ↓
Upload to eBay
```

For existing listings:

```text
eBay Inventory
        ↓
price_and_stock_update_automation.py
        ↓
Priceline API
        ↓
Update eBay Price & Stock
```

---

# Scripts

## 1. sku_scraper.py

Collects all product SKUs from Priceline categories.

### Features

* Retrieves products from multiple Priceline categories
* Handles pagination
* Generates a unique SKU list
* Exports results to CSV

### Output

```text
sku_list_YYYYMMDD.csv
```

### Run

```bash
python sku_scraper.py
```

---

## 2. sku_details_scraper.py

Retrieves detailed product information for each SKU.

### Features

* Product title
* Price
* Stock quantity
* Brand
* Product description
* Ingredients
* Instructions
* Images
* Category hierarchy

### Input

```text
sku_list_YYYYMMDD.csv
```

### Output

```text
priceline-product_list_YYYYMMDD.csv
```

### Run

```bash
python sku_details_scraper.py
```

---

## 3. generateeBayfeedFileProduct.py

Converts Priceline product data into an eBay-compatible feed.

### Features

* Creates eBay feed rows
* Applies pricing rules
* Limits inventory quantity
* Maps categories
* Populates image fields
* Generates listing descriptions

### Input

```text
priceline-product_list_YYYYMMDD.csv
```

### Output

```text
marketplace_feed_YYYYMMDD.csv
```

### Run

```bash
python generateeBayfeedFileProduct.py
```

---

## 4. price_and_stock_update_automation.py

Synchronizes existing eBay listings with Priceline stock and pricing.

### Features

* Retrieves inventory items from eBay
* Retrieves current stock and pricing from Priceline
* Applies pricing rules
* Updates eBay inventory quantity
* Updates eBay listing prices

### Run

```bash
python price_and_stock_update_automation.py
```

---

# Environment Variables

Create a `.env` file:

```env
CLIENT_ID=your_ebay_client_id
CLIENT_SECRET=your_ebay_client_secret
EBAY_REFRESH_TOKEN=your_refresh_token
```

---

# Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/priceline-ebay-automation.git
cd priceline-ebay-automation
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# requirements.txt

```text
requests
pandas
python-dotenv
```

---

# Pricing Rules

### Feed Generation

```text
Price = Priceline Price × 1.3
```

Additional surcharge may be applied for products that are not eligible for OnePass delivery.

### Price Synchronization

```text
Price = Priceline Price × 1.2
```

Additional surcharge may be applied for products that are not eligible for OnePass delivery.

---

# Stock Rules

Maximum stock exposed to eBay:

```text
3 units
```

Out-of-stock products are excluded from feed generation.

---

# Data Sources

### Priceline API

Used for:

* Product discovery
* Product details
* Pricing
* Inventory levels
* Images
* Categories

### eBay APIs

Used for:

* OAuth authentication
* Inventory retrieval
* Offer retrieval
* Inventory quantity updates
* Price updates

---

# Notes

* This project is intended for marketplace automation and inventory synchronization.
* Product information is sourced directly from Priceline APIs.
* eBay inventory updates require valid OAuth credentials.
* Environment variables must never be committed to source control.

---
