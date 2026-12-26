# Vendor-Diversity-Enterprise-Supply-Chain-Analysis
## SQL Server ETL Pipeline (`SpotifyProducer2`)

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
