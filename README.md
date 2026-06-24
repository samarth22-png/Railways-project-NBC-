# Bearing Inspection PDF Automation System

A production-ready Python automation pipeline designed to ingest, extract, validate, and store bearing parameters from quality inspection reports. The system dynamically parses both native digital PDFs and scanned (image-only) reports, saving structured records to both a styled **Microsoft Excel spreadsheet** and a **SQL Server Express Database**.

Additionally, the system features a **real-time background folder watcher** to automatically process incoming inspection reports as soon as they are dropped.

---

## 🛠️ System Architecture & Components

```text
bearing-inspection-system/
├── config/
│   └── settings.yaml          # System configurations (paths, Excel, SQL connection, OCR options)
├── logs/                      # Centralized directory for system logs (rotating log handler)
├── output/                    # Destination directory for the processed Excel spreadsheets
├── src/                       # Core pipeline source files
│   ├── config_manager.py      # Safe configuration loader and parser
│   ├── db_writer.py           # SQL Server Express insertion (pyodbc batch executemany)
│   ├── excel_writer.py        # Pandas & openpyxl spreadsheet writer with warning formatting
│   ├── field_extractor.py     # Regex/regex-based parsers for NBC Bearing Quality & Grinding formats
│   ├── logger_util.py         # Standardized console + file-based rotating logger
│   ├── main.py                # Package entry-point wrapper
│   ├── ocr_engine.py          # PDF-to-image converter & Tesseract OCR text extractor
│   └── pdf_reader.py          # Native text extractor and digital/scanned auto-detector
├── check_db.py                # Database helper to query and verify database records
├── main.py                    # Root orchestrator that runs the end-to-end extraction pipeline
├── watch_folder.py            # Event-driven watchdog service monitoring directory for new PDFs
├── Start_Folder_Watcher.bat   # Windows batch file to start directory watcher service
├── run_silently.vbs           # VBScript daemon wrapper to run the watcher silently in background
└── requirements.txt           # Python application dependencies
```

---

## ✨ Features

- **Smart PDF Detection**: Distinguishes native/digital text PDFs from image-only scanned PDFs. It uses native libraries (`pdfplumber` / `pypdf`) for digital files and falls back to Optical Character Recognition (OCR) via `Tesseract` only when necessary to optimize performance.
- **Robust Field Extraction**: Formats text patterns into structured records, supporting multiple report styles (e.g., *NBC Bearing Quality*, *Grinding Machine Profiles* / *PGI2000*).
- **Dual Persistence Targets**:
  - **Excel**: Automatically appends parsed parameters into a standardized spreadsheet schema.
  - **Database**: Performs batch-inserts into a **Microsoft SQL Server Express** instance using `pyodbc`.
- **Automatic Event Monitoring**: Continually monitors the configured directory for newly added PDF files and processes them on-the-fly without polling timers.
- **Silent Background Daemon**: Launches the watcher process completely hidden in the background on Windows using a VBScript wrapper.

---

## 📊 Database Schema

The SQL Server Express table is structured as follows:

| Column | Data Type | Description |
| :--- | :--- | :--- |
| **ID** | `INT` (PK, Identity) | Auto-incremented unique row ID |
| **Year** | `VARCHAR(10)` | Inspection Year (e.g. `2026`) |
| **Month** | `VARCHAR(20)` | Inspection Month name (e.g. `JUNE-2026`) |
| **Date** | `VARCHAR(20)` | Date of the inspection (`DD-MM-YYYY`) |
| **Shift** | `VARCHAR(5)` | Operating shift (e.g. `A`, `B`, `C`) |
| **Part** | `VARCHAR(50)` | Inspected section (e.g. `inner`, `outer`) |
| **Operation** | `VARCHAR(100)` | Operation type (e.g. `BORE`, `RACENAY`) |
| **TR** | `FLOAT` | Surface parameter value (Ra/Roughness) |
| **RA** | `FLOAT` | Surface Roughness value (Ra) |
| **PT** | `FLOAT` | Profile/Peak tolerance value |
| **Curvature** | `VARCHAR(50)` | Radius / curvature metrics |
| **SourceFile** | `VARCHAR(255)` | Name of the source report PDF |
| **ProcessedAt** | `DATETIME` | Timestamp when the record was processed |

*To verify your database connection and inspect recent records, run:*
```bash
python check_db.py
```

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python 3.8+**
- **Tesseract OCR**: Download and install Tesseract. Under Windows, the default expected location is `C:\Program Files\Tesseract-OCR\tesseract.exe`.
- **Microsoft ODBC Driver 17 for SQL Server**: Required for database integration.

### 2. Installation
Clone the repository and set up a virtual environment:
```bash
# Initialize virtual environment
python -m venv venv
venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 3. Configuration
Customize settings in [config/settings.yaml](file:///c:/Users/Samarth/Desktop/internship/config/settings.yaml):
- **`paths.watch_dir`**: Folder monitored for new PDF documents.
- **`database.enabled`**: Set to `true` to persist parsed records directly to SQL Server Express.
- **`database.connection_string`**: Update server, instance name, and database credentials as needed.

---

## 💻 How to Run

### Command Line Execution
Process a single PDF or a directory manually:
```bash
# Process a folder or file explicitly passed
python main.py "C:\path\to\report.pdf"

# Process default folder configured in settings.yaml / main.py
python main.py
```

### Active Folder Watcher Daemon
Monitor folder events (new reports added) in real-time:
- **Interactive Console Window**: Double-click [Start_Folder_Watcher.bat](file:///c:/Users/Samarth/Desktop/internship/Start_Folder_Watcher.bat) or run:
  ```cmd
  Start_Folder_Watcher.bat
  ```
- **Silent Background Execution**: Double-click [run_silently.vbs](file:///c:/Users/Samarth/Desktop/internship/run_silently.vbs). This runs the watcher service as a hidden background command process. Logs can be verified in `logs/bearing_inspection.log` or the console output files `watcher_out.log` / `watcher_err.log`.
