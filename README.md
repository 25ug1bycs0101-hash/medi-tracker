# Campus First-Aid Medicine Stock & Expiry Tracker

A complete, offline-capable inventory management system built with **Python**, **Streamlit**, and **SQLite** for tracking medicine stock, batch quantities, expiry dates, and reorder alerts in a campus first-aid room.

> **Disclaimer:** This application is only for inventory management, not medical advice.

## Features

- **Dashboard**: Real-time metric cards (total batches, total units, unique medicines, expired batches, nearing expiry, low-stock batches) and interactive charts.
- **Add Medicine Stock**: Form with validation to add medicine batches, preventing negative quantities and empty required fields.
- **Update Stock Quantities**: Increase or decrease stock per batch, supporting multiple batches of the same medicine while preventing negative stock.
- **Search Medicines**: Case-insensitive search by medicine name with clear feedback when no records match.
- **Expiry Tracker**: Categorizes medicines into **Expired** (Red), **Expiring Within 30 Days** (Orange), and **Valid** (Green) with days remaining.
- **Low-Stock Alerts**: Highlights batches where available quantity is less than or equal to the reorder level.
- **Stock Summary Reports**: Summary metrics, storage location breakdown chart, and one-click CSV report download.

## Technology Stack

- **Language**: Python 3.10+
- **Frontend / UI**: Streamlit
- **Database**: SQLite (`medicine_stock.db`)
- **Environment**: Python Virtual Environment (`venv`)

## Database Structure

SQLite database: `medicine_stock.db`  
Table: `medicines`

| Column | Type | Constraints |
| --- | --- | --- |
| `medicine_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `medicine_name` | `TEXT` | `NOT NULL` |
| `batch_number` | `TEXT` | `NOT NULL` |
| `quantity` | `INTEGER` | `NOT NULL CHECK(quantity >= 0)` |
| `unit` | `TEXT` | `NOT NULL` |
| `expiry_date` | `DATE` | `NOT NULL` |
| `reorder_level` | `INTEGER` | `NOT NULL CHECK(reorder_level >= 0)` |
| `storage_location` | `TEXT` | `NOT NULL` |

## Installation Steps (Windows 11)

```powershell
cd medicine-inventory
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Execution Instructions

```powershell
streamlit run app.py
```

## Screenshots

_Add screenshots of the Dashboard, Expiry Tracker, and Stock Reports here._

## Future Enhancements

- Barcode / QR code scanning for faster batch entry
- Multi-user role-based access control
- Automated email/SMS alerts for low-stock and expiring medicines
- Supplier management and purchase order tracking
