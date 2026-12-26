# Vendor-Diversity-Enterprise-Supply-Chain-Analysis
## Data Sources & Tech Stack

* **Data Sources:** Last.fm, Spotify, [benjaminbenben](https://benjaminbenben.com/lastfm-to-csv/) (CSV exporter), and Genius API
* **Analysis & Engineering Tools:** PowerShell, Microsoft Excel, Python (Thonny), Microsoft SQL Server (SSMS), and Microsoft Power BI

---

## End-to-End ETL & Analysis Pipeline

Before building the pipeline, I defined the core business question—measuring catalog concentration and 3rd-party producer reliance using HHI and Pareto analysis—and mapped out the tools required at each stage.

| Stage | Tool | Implementation |
| :--- | :--- | :--- |
| **Stage 1: Scrobble Access** | Last.fm & Spotify | Linked Last.fm to Spotify (6+ months prior) to capture historical listening logs as the base dataset. |

| **Stage 2: Data Extraction** | benjaminbenben | Exported raw Last.fm listening history into structured CSV files. |

| **Stage 3: Local Staging & Cleanup** | Microsoft Excel | Staged monthly listening logs, checked for null values, missing credits, and inaccurate records, and added a placeholder column for producer credits. |

| **Stage 4: Metadata Enrichment** | Genius API Client | Queried the Genius knowledge base to retrieve producer credit metadata for each track. |

| **Stage 5: Scripting & Automation** | Python | Built an automated script to query the Genius API and map producer credits directly into the corresponding spreadsheet rows *(details below)*. |

| **Stage 6: Batch Execution & Env Setup** | PowerShell | Configured the runtime environment, passed the Genius API token securely, and executed the Python enrichment script. |

| **Stage 7: Relational Storage & Modeling** | Microsoft SQL Server (SSMS) | Loaded cleaned data into a 3NF relational schema and built T-SQL transformation views (e.g., `vw_ProducerDependencyIndex`) to calculate HHI and Share of Voice *(details below)*. |

| **Stage 8: Analytics & Visualization** | Microsoft Power BI | Connected to SQL Server to build an interactive dashboard featuring Pareto curves, HHI gauges, artist single-producer reliance scatter plots, and risk-tier audit tables. |
