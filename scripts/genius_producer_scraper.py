"""
Genius Producer Credit Scraper
-------------------------------
Reads an Excel file with columns: Artist, Album, Song
Looks up each song on Genius, pulls producer credits, and writes
a CSV with the producers listed as a comma-separated string.

Processes rows in batches of 50 to stay easy on the API and to
save progress incrementally (so a crash partway through doesn't
lose everything already fetched).

SETUP
-----
1. Get Genius API token:
   https://genius.com/api-clients  -> "New API Client" -> generate token
2. Set it as an environment variable before running:
     export GENIUS_ACCESS_TOKEN="token_here"
   (On Windows PowerShell:  $env:GENIUS_ACCESS_TOKEN="token_here")
3. Install dependencies:
     pip install requests pandas openpyxl

USAGE
-----
python genius_producer_scraper.py input.xlsx output.csv

Optional flags:
  --artist-col   name of the artist column (default: "Artist")
  --album-col    name of the album column  (default: "Album")
  --song-col     name of the song column   (default: "Song")
  --batch-size   rows per batch            (default: 50)
"""

import argparse
import csv
import os
import sys
import time

import pandas as pd
import requests

GENIUS_BASE_URL = "https://api.genius.com"


def get_session(token: str) -> requests.Session:
    session = requests.Session()
    session.headers.update({"Authorization": f"Bearer {token}"})
    return session


def search_song(session: requests.Session, artist: str, song: str, retries: int = 3):
    """Search Genius for a song and return the best-matching hit's song id, or None."""
    query = f"{artist} {song}"
    for attempt in range(retries):
        try:
            resp = session.get(
                f"{GENIUS_BASE_URL}/search",
                params={"q": query},
                timeout=15,
            )
            if resp.status_code == 429:
                time.sleep(2 * (attempt + 1))
                continue
            resp.raise_for_status()
            hits = resp.json().get("response", {}).get("hits", [])
            break
        except requests.RequestException:
            time.sleep(2 * (attempt + 1))
            hits = []
    else:
        return None

    if not hits:
        return None

    artist_lower = artist.strip().lower()
    song_lower = song.strip().lower()

    # Prefer a hit where both artist and title reasonably match.
    best = None
    for hit in hits:
        result = hit.get("result", {})
        primary_artist = result.get("primary_artist", {}).get("name", "").lower()
        title = result.get("title", "").lower()
        if artist_lower in primary_artist and song_lower in title:
            return result.get("id")
        if best is None and artist_lower in primary_artist:
            best = result.get("id")

    if best is not None:
        return best

    # Fall back to the top search result if nothing matched well.
    return hits[0].get("result", {}).get("id")


def get_producers(session: requests.Session, song_id: int, retries: int = 3):
    """Fetch a song by id and extract producer names."""
    for attempt in range(retries):
        try:
            resp = session.get(f"{GENIUS_BASE_URL}/songs/{song_id}", timeout=15)
            if resp.status_code == 429:
                time.sleep(2 * (attempt + 1))
                continue
            resp.raise_for_status()
            song = resp.json().get("response", {}).get("song", {})
            break
        except requests.RequestException:
            time.sleep(2 * (attempt + 1))
            song = {}
    else:
        return []

    producers = [p.get("name") for p in song.get("producer_artists", []) if p.get("name")]

    if not producers:
        # Fall back: some songs list producers under custom_performances
        # instead of the dedicated producer_artists field.
        for perf in song.get("custom_performances", []) or []:
            label = (perf.get("label") or "").lower()
            if "produc" in label:
                producers.extend(
                    a.get("name") for a in perf.get("artists", []) if a.get("name")
                )

    return producers


def process_batch(session, batch_rows, artist_col, album_col, song_col):
    results = []
    for _, row in batch_rows.iterrows():
        artist = str(row[artist_col]).strip()
        album = str(row[album_col]).strip()
        song = str(row[song_col]).strip()

        producers = []
        try:
            song_id = search_song(session, artist, song)
            if song_id:
                producers = get_producers(session, song_id)
        except Exception as e:
            print(f"  ! Error on '{artist} - {song}': {e}", file=sys.stderr)

        producer_str = ", ".join(producers) if producers else ""
        status = producer_str if producer_str else "NOT FOUND"
        print(f"  {artist} - {song}: {status}")

        results.append(
            {
                "Artist": artist,
                "Album": album,
                "Song": song,
                "Producers": producer_str,
            }
        )
        # Don't overuse the API
        time.sleep(0.5)

    return results


def main():
    parser = argparse.ArgumentParser(description="Scrape producer credits from Genius.")
    parser.add_argument("input_file", help="Path to input .xlsx file")
    parser.add_argument("output_file", help="Path to output .csv file")
    parser.add_argument("--sheet", default=0, help="Sheet name or index to read (default: first sheet)")
    parser.add_argument("--artist-col", default="Artist")
    parser.add_argument("--album-col", default="Album")
    parser.add_argument("--song-col", default="Song")
    parser.add_argument(
        "--no-header",
        action="store_true",
        help="Use this if the sheet has NO header row (data starts on row 1). "
        "In this mode --artist-col/--album-col/--song-col must be column numbers "
        "(0 = first column, 1 = second, etc.) instead of names.",
    )
    parser.add_argument("--batch-size", type=int, default=50)
    args = parser.parse_args()

    token = os.environ.get("GENIUS_ACCESS_TOKEN")
    if not token:
        sys.exit(
            "ERROR: Set the GENIUS_ACCESS_TOKEN environment variable first.\n"
            "Get a free token at https://genius.com/api-clients"
        )

    # Try to use --sheet as a sheet index (e.g. "0") if it's numeric, otherwise treat as a name.
    sheet = args.sheet
    if isinstance(sheet, str) and sheet.isdigit():
        sheet = int(sheet)

    if args.no_header:
        df = pd.read_excel(args.input_file, sheet_name=sheet, header=None)
        # Columns are now integers 0, 1, 2, ... so col args must be integers too.
        try:
            args.artist_col = int(args.artist_col)
            args.album_col = int(args.album_col)
            args.song_col = int(args.song_col)
        except ValueError:
            sys.exit(
                "ERROR: With --no-header, --artist-col/--album-col/--song-col must be "
                "column numbers (0, 1, 2, ...), not names."
            )
    else:
        df = pd.read_excel(args.input_file, sheet_name=sheet)

    for col in (args.artist_col, args.album_col, args.song_col):
        if col not in df.columns:
            sys.exit(f"ERROR: Column '{col}' not found. Available columns: {list(df.columns)}")

    session = get_session(token)

    all_results = []
    total = len(df)
    batch_size = args.batch_size

    for start in range(0, total, batch_size):
        end = min(start + batch_size, total)
        print(f"\nBatch {start + 1}-{end} of {total}:")
        batch = df.iloc[start:end]
        batch_results = process_batch(
            session, batch, args.artist_col, args.album_col, args.song_col
        )
        all_results.extend(batch_results)

        # Save progress after every batch so partial runs aren't lost.
        with open(args.output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["Artist", "Album", "Song", "Producers"])
            writer.writeheader()
            writer.writerows(all_results)

    print(f"\nDone. Wrote {len(all_results)} rows to {args.output_file}")


if __name__ == "__main__":
    main()
