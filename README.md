# Vendor-Diversity-Enterprise-Supply-Chain-Analysis

(The Producer Concentration & Dependency Index)

## The Business Question

> **How heavily reliant is the listening catalog on a concentrated subset of 3rd-party producers, and what is the concentration risk exposure (HHI) if top producers stop releasing music? What is the current impact of each producer?**

## How I Framed It

Instead of looking at my listening history as just a list of songs, I framed it like a **3rd-party vendor supply agreement**—similar to tracking where farm produce comes from and what happens if a key supplier's crop falls short.

- **The Storefront (Artists):** What listeners see on the surface, like the brand name on the shelf.
- **The 3rd-Party Vendors (Producers):** The behind-the-scenes contributors actually building the tracks.
- **The Supply (Streams & Songs):** The listening volume (~33K streams across ~6K unique songs) keeping the catalog running.

If one or two key producers suddenly stopped releasing music, how much of the catalog would take a hit—and how concentrated is that reliance right now?

## What the Data Shows
- **Overall Catalog Status — Low Risk (Diversified):** The catalog has an **HHI Score of 323** (`< 1,500` means diversified rather than overly reliant on one supplier).
- **Top Producer Share:** Even with a diversified catalog, the **Top 10 producers account for 43.63%** of total streams (Top 25: **54.96%**, Top 50: **63.23%**).
- **Current Impact by Producer:** **The Alchemist (10.25% SoV)** and **The Neptunes (7.58% SoV)** carry the highest individual shares as anchor producers, followed by **BNYX**, **KAYTRANADA**, and **Pharrell Williams** in the moderate tier.
- **Single-Producer Reliance:** Measuring each artist's `Max Single-Producer Reliance %` shows which artists lean completely (`100%`) on one producer versus those pulling from a wider mix.

## Data Sources & Tech Stack

- **Data Sources:** [Last.fm](https://www.last.fm/home), Spotify, [benjaminbenben](https://benjaminbenben.com/lastfm-to-csv/) (CSV exporter), and [Genius API](https://genius.com/api-clients)
- **Analysis & Engineering Tools:** PowerShell, Microsoft Excel, Python (Thonny), Microsoft SQL Server (SSMS), and Microsoft Power BI

Visualization Version 1 - Current Concentration Risk Exposure
![Dashboard](visualization/ProducerDependencyReport.pdf)

Visualization Version 2 (Future Enhancement) - Producer Removal Simulation

## Sample Data (`data/`)

To keep full personal listening history out of the public repository, the `data/` folder contains a 25-row before-and-after sample:

- **[`sample_uncleaned_25rows.csv`](data/sample_uncleaned_25rows.csv):** Raw listening logs for producer credit matching exported from benjaminbenben prior to cleanup and metadata enrichment.
- **[`sample_cleaned_25rows.csv`](data/sample_cleaned_25rows.csv):** Cleaned 25-row sample after standardization including cleaned characters, combined with new producer credits and existing listening logs generated from Last.fm.

---

## End-to-End ETL & Analysis Pipeline

Before building the pipeline, I defined the core business question—measuring catalog concentration and 3rd-party producer reliance using HHI and Pareto analysis—and mapped out the tools required at each stage.

| Stage | Tool(s) | Implementation |
| :--- | :--- | :--- |
| **Stage 1: Scrobble Access** | Last.fm & Spotify | Linked Last.fm to Spotify (6+ months prior) to capture historical listening logs as the base dataset. |
| **Stage 2: Data Extraction** | benjaminbenben | Exported raw Last.fm listening history into structured CSV files. |
| **Stage 3: Local Staging & Cleanup** | Microsoft Excel | Staged monthly listening logs, checked for null values, missing credits, and inaccurate records, and added a placeholder column for producer credits. |
| **Stage 4: Metadata Enrichment** | Genius API Client | Queried the Genius knowledge base to retrieve producer credit metadata for each track. |
| **Stage 5: Scripting & Automation** | Python | Built an automated script to query the Genius API and map producer credits directly into the corresponding spreadsheet rows *(details below)*. |
| **Stage 6: Batch Execution & Env Setup** | PowerShell & Microsoft Excel | Configured the runtime environment, passed the Genius API token securely, and executed the Python enrichment script. Updated the spreadsheets to include all data. |
| **Stage 7: Relational Storage & Modeling** | Microsoft SQL Server (SSMS) | Loaded cleaned data into a 3NF relational schema and built T-SQL transformation views (e.g., `vw_ProducerDependencyIndex`) to calculate HHI and Share of Voice *(details below)*. |
| **Stage 8: Analytics & Visualization** | Microsoft Power BI | Connected to SQL Server to build an interactive dashboard featuring Pareto curves, HHI gauges, artist single-producer reliance scatter plots, and risk-tier audit tables. |

---

## Python Automation: Genius Producer Credit Scraper (`genius_producer_scraper.py`)

While streaming platforms prominently display performing artists, the producers who build the soundscapes, arrangements, and beats behind those tracks are often left out of raw listening exports. This script bridges that gap—both to power accurate concentration analysis and to ensure producers receive proper credit for the work they contribute to every song.

### What It Does
- **Automated Metadata Enrichment:** Reads track records from a staged Excel workbook (`input.xlsx`), queries the **Genius API** (`/search` and `/songs/{song_id}`), and outputs an enriched CSV (`output.csv`) with matched producer credits.
- **Accurate Credit Attribution:** Captures full producer metadata (including co-producers) so behind-the-scenes contributors are directly linked to the songs they shaped before loading into SQL Server.
- **Secure Credential Handling:** Authenticates using a Bearer token read from the `GENIUS_ACCESS_TOKEN` environment variable—no API keys are hardcoded in the repository.
- **CLI-Ready Workflow:** Built with `argparse` and `requests.Session` for clean execution from PowerShell or a standard terminal.

### Usage
```bash
# Set your Genius API token (PowerShell)
$env:GENIUS_ACCESS_TOKEN="your_token_here"

# Run the scraper
python genius_producer_scraper.py input.xlsx output.csv

```

## SQL Server ETL Pipeline (`SpotifyProducer2`)

(`SQL/`)

Once the Python scraper enriched the monthly CSVs with producer credits, the data moved into **Microsoft SQL Server (SSMS)** through a three-phase T-SQL pipeline designed to eliminate redundancy, enforce referential integrity, and power the Power BI dashboard.

### Phase 1: Raw Staging & Data Hygiene
* **Bulk Ingestion:** Loaded the enriched monthly CSV exports into a dedicated staging table (`dbo.Staging_StreamingLogs`) configured with UTF-8 support and widened string columns to prevent character corruption and truncation errors during import.
* **Deduplication & Auditing:** Identified and removed duplicate scrobble records and checked for null or mismatched entries across song, artist, and producer fields before promoting records into production tables.

### Phase 2: 3NF Normalization & Schema Design
To prevent double-counting and handle tracks with multiple co-producers, the flat staging table was normalized into four relational tables:
* **`Producers`:** Master dimension table of unique producers.
* **`Songs`:** Master track dimension enforced with a composite unique constraint (`UQ_Song_Artist`) to prevent duplicate song records.
* **`SongProducers`:** Many-to-many junction (bridge) table created by parsing comma-separated producer credits so every co-producer receives individual attribution on shared tracks.
* **`StreamingLogs`:** Transactional fact table recording each listening event linked back to `Songs`.

### Phase 3: Analytical Views & Business Logic
Built reusable T-SQL views to transform the normalized tables into analytics-ready metrics:
* **`vw_MonthlyStreamingLogDetails`:** Reassembles normalized track logs using `STRING_AGG` to display full co-producer credit strings cleanly alongside monthly listening history.
* **`vw_ProducerDependencyIndex`:** Aggregates producer stream volume, unique songs produced, dependency rank, **Share of Voice (`SoV %`)**, cumulative Pareto share, and **Herfindahl-Hirschman Index (`HHI`)** concentration metrics consumed directly by Power BI.

