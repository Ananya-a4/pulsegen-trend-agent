import pandas as pd
from google_play_scraper import Sort, reviews
import os
from datetime import datetime
import time

# --- CONFIGURATION ---
APP_ID = 'com.ubercab'
START_DATE = datetime(2024, 6, 1)
OUTPUT_DIR = 'data/daily_batches/'
MAX_REVIEWS = 15000  # Safety cap to avoid unbounded fetching

# --- SETUP ---
def setup_environment():
    """Create necessary directories if they don't exist."""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"[INFO] Created directory: {OUTPUT_DIR}")

def fetch_reviews():
    """
    Fetch reviews from Google Play Store starting from START_DATE.
    Handles pagination using continuation tokens.
    """
    all_fetched_reviews = []
    continuation_token = None
    
    print(f"[INFO] Starting data ingestion for {APP_ID}...")
    print(f"[INFO] Targeted start date: {START_DATE.date()}")
    
    stop_fetching = False
    
    while not stop_fetching and len(all_fetched_reviews) < MAX_REVIEWS:
        try:
            # Fetch batch of reviews (200 is max per page)
            result, continuation_token = reviews(
                APP_ID,
                lang='en', 
                country='us', 
                sort=Sort.NEWEST, 
                count=200, 
                continuation_token=continuation_token
            )
            
            if not result:
                break
                
            for r in result:
                review_at = r['at']
                
                # Stop once we cross the June 1, 2024 cutoff
                if review_at < START_DATE:
                    stop_fetching = True
                    break
                
                all_fetched_reviews.append({
                    'reviewId': r['reviewId'],
                    'content': r['content'],
                    'score': r['score'],
                    'at': r['at'],
                    'userName': r['userName']
                })
            
            print(f"[PROGRESS] Fetched {len(all_fetched_reviews)} reviews so far...")
            
            # Stop if we reached the safety cap
            if len(all_fetched_reviews) >= MAX_REVIEWS:
                print(f"[INFO] Reached MAX_REVIEWS limit ({MAX_REVIEWS}). Stopping fetch.")
                break
            
            # Stop if no more pages are available
            if not continuation_token:
                break
                
            # Rate limiting safety
            time.sleep(0.5)
            
        except Exception as e:
            print(f"[ERROR] Error during fetching: {e}")
            break

    return all_fetched_reviews

def save_daily_batches(review_list):
    """
    Group reviews by date and save to individual CSV files.
    Appends to existing files and avoids duplicates.
    """
    if not review_list:
        print("[WARN] No reviews fetched to process.")
        return

    df = pd.DataFrame(review_list)
    
    # Extract date string for grouping
    df['date_key'] = df['at'].dt.strftime('%Y-%m-%d')
    
    grouped = df.groupby('date_key')
    
    for date_str, group in grouped:
        file_name = f"{date_str}.csv"
        file_path = os.path.join(OUTPUT_DIR, file_name)
        
        batch_to_save = group.drop(columns=['date_key'])
        
        if os.path.exists(file_path):
            existing_df = pd.read_csv(file_path)
            existing_df['at'] = pd.to_datetime(existing_df['at'])
            
            combined_df = pd.concat([existing_df, batch_to_save])
            final_df = combined_df.drop_duplicates(
                subset=['reviewId']
            ).sort_values(by='at', ascending=False)
            
            final_df.to_csv(file_path, index=False)
            print(f"[SUCCESS] Updated {file_name} (Total reviews: {len(final_df)})")
        else:
            batch_to_save.to_csv(file_path, index=False)
            print(f"[SUCCESS] Created {file_name} (New reviews: {len(batch_to_save)})")

def main():
    """Main execution flow."""
    setup_environment()
    reviews_data = fetch_reviews()
    save_daily_batches(reviews_data)
    print("[DONE] Task-1 Data Ingestion completed successfully.")

if __name__ == "__main__":
    main()
