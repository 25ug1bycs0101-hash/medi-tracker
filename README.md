# Campus First-Aid Medicine Stock & Expiry Tracker

A complete, offline-capable inventory management system built with **Python 3**, **Streamlit**, and **SQLite** for tracking medicine stock, batch quantities, expiry dates, and reorder alerts in a campus first-aid room.

> **Disclaimer:** This application is only for inventory management, not medical advice.

## Quick Start

From the project directory in Windows PowerShell:

```powershell
cd C:\Users\rakes\OneDrive\Desktop\AI\medicine-inventory
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Then open **<http://localhost:8501>** in a browser. Streamlit also prints the local URL in the terminal. For network access, use the Network URL shown in the terminal, for example `http://192.168.x.x:8501`.

To stop the app, press `Ctrl+C` in the terminal.

## Features

- **Dashboard** — View total batches, units, unique medicines, expired batches, near-expiry batches, low-stock batches, and inventory charts.
- **Add Medicine** — Register a medicine with batch number, quantity, unit, expiry date, reorder level, and storage location.
- **Update Stock** — Increase or decrease quantity for a selected batch while preventing negative stock.
- **Search Medicine** — Search batch records by a medicine name using case-insensitive partial matching.
- **Expiry Tracker** — Categorize batches as expired, expiring within 30 days, or valid. The 30-day threshold is inclusive.
- **Low Stock** — List batches whose quantity is less than or equal to their reorder level.
- **Stock Reports** — Review summary metrics, storage-location totals, and download a complete CSV report.
- **Offline Database** — Inventory data is stored locally; no external database or account is required.

## Technology Stack

- **Language:** Python 3.10 or newer
- **UI:** Streamlit
- **Data/Charts:** Pandas
- **Database:** SQLite
- **Environment:** Python virtual environment (`.venv`)

## Project Structure

```text
medicine-inventory/
├── app.py                  # Streamlit UI and page routing
├── database.py             # SQLite setup and inventory operations
├── medicine_stock.db       # Local SQLite database (created automatically)
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
└── .streamlit/
    └── config.toml         # Streamlit theme settings
```

## Database Structure

The application creates `medicine_stock.db` automatically beside `database.py`. It uses one main table named `medicines`.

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

The combination of `medicine_name` and `batch_number` is unique, so the same batch cannot be added twice for the same medicine.

## Windows Setup

### 1. Prerequisites

- Windows 10 or 11
- Python 3.10 or newer
- PowerShell

Confirm the Python installation:

```powershell
python --version
```

### 2. Create and Activate a Virtual Environment

```powershell
cd C:\Users\rakes\OneDrive\Desktop\AI\medicine-inventory
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, allow scripts for the current user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Then activate the environment again.

### 3. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Run the Application

```powershell
streamlit run app.py
```

The app runs on **<http://localhost:8501>** by default. If that port is already in use, Streamlit may print and open the next available port.

## Common Commands

| Task | Command |
| --- | --- |
| Activate virtual environment | `.\.venv\Scripts\Activate.ps1` |
| Start the app | `streamlit run app.py` |
| Start on a specific port | `streamlit run app.py --server.port 8502` |
| Allow access on the local network | `streamlit run app.py --server.address 0.0.0.0` |
| Deactivate virtual environment | `deactivate` |

## Using the App

1. Open **Dashboard** to review current inventory totals and charts.
2. Open **Add Medicine** to enter a new medicine batch.
3. Open **Update Stock** to add or remove units from an existing batch.
4. Use **Search Medicine** to find records by medicine name.
5. Use **Expiry Tracker** to review expired and near-expiry batches.
6. Check **Low Stock** regularly for restocking needs.
7. Open **Stock Reports** to download a CSV export.

## Data and Backup

- The database is stored in `medicine_stock.db` in the project directory.
- The database file is created automatically when the app starts.
- Back up this file before moving or replacing the application.
- To preserve existing data, do not delete `medicine_stock.db`.
- CSV exports include inventory data such as quantity, expiry status, reorder level, and storage location.

## Troubleshooting

### Streamlit is not recognized

Activate the virtual environment and install dependencies again:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### The page does not open

Verify that the terminal is still running the app, then open **<http://localhost:8501>** manually. If Streamlit reports a different port, use the URL shown in the terminal.

### Database or table errors

Restart the app. `database.py` initializes the `medicines` table at startup. Check that `medicine_stock.db` is writable and is not being locked by another process.

### Cannot activate the virtual environment

Run the PowerShell execution-policy command in the setup section, open a new PowerShell window, and activate `.venv` again.

## Screenshots

Screenshots can be added here:

- Dashboard
- Add Medicine form
- Update Stock page
- Expiry Tracker
- Low Stock alerts
- Stock Reports

## Future Enhancements

- Barcode / QR code scanning for faster batch entry
- Multi-user role-based access control
- Automated email/SMS alerts for low-stock and expiring medicines
- Supplier management and purchase order tracking
- Database backup and restore tools
