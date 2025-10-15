
# Delhi Courts Cause List Scraper

A Python-based web scraper to automatically search, download, and manage cause lists from the Delhi Courts website.

## Features

- Automated scraping of Delhi Courts website for cause lists
- PDF download functionality
- Dual output format (JSON and text files)
- Real-time console logging
- Optional web interface (Flask)
- File management and organization
- Robust error handling

---

## Installation

1. Create project directory:
```powershell
mkdir eCourts_Scraper
cd eCourts_Scraper
```

2. Install required dependencies:
```powershell
pip install requests beautifulsoup4
```

3. (Optional) For the web interface:
```powershell
pip install flask
```

4. (Optional) If you need Selenium/webdriver support:
```powershell
pip install selenium webdriver-manager
```

---

## File Structure

eCourts_Scraper/
- simple_scraper.py
- app.py
- test_scraper.py
- requirements.txt
- setup.bat
- downloads/
  - cause_list_*.pdf
- results/
  - cause_list_results_*.json
  - cause_list_results_*.txt
- templates/
  - index.html

---

## Usage

### Command Line Interface (Recommended)

Run the simple scraper:
```powershell
python simple_scraper.py
```

Example interaction:
- Enter date (YYYY-MM-DD) or press Enter for today: `2024-01-15`

Console output sample:
```
Starting search for date: 2024-01-15
[2024-01-15 10:30:45] Starting cause list search...
[2024-01-15 10:30:46] Found 5 potential cause list links
[2024-01-15 10:30:47] Downloaded: cause_list_20240115_1234.pdf
[2024-01-15 10:30:48] Results saved to JSON and text files
```

### Web Interface

Start the web application:
```powershell
python app.py
```
Open in browser:
http://localhost:5000

---

## Test Website Connectivity

Run:
```powershell
python test_scraper.py
```

---

## Input Examples

- Specific date: `2024-01-15`
- Short format: `2024-1-15`
- Press Enter to use today's date

Examples:
```powershell
# Today's date
python simple_scraper.py
# [Press Enter]

# Specific date
python simple_scraper.py
# Enter: 2024-01-15
```

---

## Output Examples

Console output:
```
[2024-01-15 10:30:45] Starting cause list search...
[2024-01-15 10:30:45] Target date: 2024-01-15
[2024-01-15 10:30:45] Website: https://newdelhi.dcourts.gov.in/
[2024-01-15 10:30:46] Step 1: Finding cause list links...
[2024-01-15 10:30:47] Found 8 potential cause list links
[2024-01-15 10:30:49] Successfully downloaded: cause_list_20240115_1234.pdf (24567 bytes)
[2024-01-15 10:30:50] Results saved to: results/cause_list_results_20240115_103045.json
[2024-01-15 10:30:50] Results saved to: results/cause_list_results_20240115_103045.txt
[2024-01-15 10:30:50] Search completed successfully
```

JSON output example (results/cause_list_results_20240115_103045.json):
```json
{
  "status": "success",
  "message": "Successfully downloaded 1 new PDF files",
  "downloaded_files": [
    {
      "filename": "cause_list_20240115_1234.pdf",
      "filepath": "downloads/cause_list_20240115_1234.pdf",
      "url": "https://newdelhi.dcourts.gov.in/sample-cause-list.pdf",
      "name": "Cause List PDF",
      "size": 24567,
      "status": "downloaded"
    }
  ],
  "found_links": [
    {
      "url": "https://newdelhi.dcourts.gov.in/sample-cause-list.pdf",
      "text": "Daily Cause List",
      "type": "pdf"
    }
  ],
  "explored_pages": 0,
  "search_date": "2024-01-15",
  "timestamp": "2024-01-15T10:30:50.123456",
  "console_output": [
    "[2024-01-15 10:30:45] Starting cause list search...",
    "[2024-01-15 10:30:47] Found 8 potential cause list links",
    "[2024-01-15 10:30:49] Successfully downloaded: cause_list_20240115_1234.pdf (24567 bytes)"
  ],
  "saved_files": {
    "json_file": "results/cause_list_results_20240115_103045.json",
    "text_file": "results/cause_list_results_20240115_103045.txt"
  }
}
```

---

## Notes & Tips

- Run the scraper inside a virtual environment:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```
- If you need robust binary packages (e.g., lxml) on Windows, consider using Conda or install Visual C++ Build Tools.
- Keep results and downloads directories under version control ignore (add to .gitignore).

---

## License

Add license information as needed.