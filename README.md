# (PYTHON SONG SCRAPER) Vendor-Diversity-Enterprise-Supply-Chain-Analysis
## Python Automation: Genius Producer Credit Scraper (`genius_producer_scraper.py`)

While streaming platforms prominently display performing artists, the producers who build the soundscapes, arrangements, and beats behind those tracks are often left out of raw listening exports. This script bridges that gap—both to power accurate concentration analysis and to ensure producers receive proper credit for the work they contribute to every song.

### What It Does
* **Automated Metadata Enrichment:** Reads track records from a staged Excel workbook (`input.xlsx`), queries the **Genius API** (`/search` and `/songs/{song_id}`), and outputs an enriched CSV (`output.csv`) with matched producer credits.
* **Accurate Credit Attribution:** Captures full producer metadata (including co-producers) so behind-the-scenes contributors are directly linked to the songs they shaped before loading into SQL Server.
* **Secure Credential Handling:** Authenticates using a Bearer token read from the `GENIUS_ACCESS_TOKEN` environment variable—no API keys are hardcoded in the repository.
* **CLI-Ready Workflow:** Built with `argparse` and `requests.Session` for clean execution from PowerShell or a standard terminal.

### Usage
```bash
# Set your Genius API token (PowerShell)
$env:GENIUS_ACCESS_TOKEN="your_token_here"

# Run the scraper
python genius_producer_scraper.py input.xlsx output.csv
