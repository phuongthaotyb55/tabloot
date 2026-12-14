import sys
from pathlib import Path

import pandas as pd

from db import get_connection


def main():
    
    if len(sys.argv) < 2:
        print("Usage: add_venue.py <path/to/venues.csv> [--dry-run]")
        sys.exit(1)

    CSV_PATH = Path(sys.argv[1])   
    df = pd.read_csv(CSV_PATH, usecols=['name','venue_id'])
    df["platform"] = "sevenrooms"

    dry_run = "--dry-run" in sys.argv
    count = 0
    
    with get_connection() as conn:
        for row in df.to_dict("records"): # "records" transform  df to {'name': '1925 at Pompadour', 'venue_id': '1925atpompadour'}
        
            conn.execute(
                """
                INSERT INTO venues(name, platform, external_id)
                VALUES (%s, %s, %s)
                ON CONFLICT (platform, external_id) DO UPDATE SET name = EXCLUDED.name
                
                """,
                (row["name"], row["platform"], row["venue_id"])
            ) 
            count +=1

        if dry_run:
            conn.rollback() # undo every inserted line before

    print(f"{'Would add/update' if dry_run else 'Added/Updated'} {count} venues")
    
        

if __name__ == "__main__":
    main()