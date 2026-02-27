"""Helper script to fetch tweets for multiple political figures."""
import subprocess
import sys
from datetime import datetime


# List of account IDs to fetch
ACCOUNT_IDS = [
    939091,        # Joe Biden -> already done
    813286,        # Unknown
    1339835893,    # Hillary Clinton (Twitter user_id, not PolitiTweet account_id)
    44196397,      # Unknown
    50393960,      # Unknown
    25073877,      # Unknown
    1074480192,    # Unknown
]


def fetch_all_accounts() -> int:
    """Fetch tweets for all accounts in the list."""
    print(f"\n{'='*60}")
    print(f"PolitiTweet Multi-Account Fetcher")
    print(f"{'='*60}")
    print(f"Total accounts to fetch: {len(ACCOUNT_IDS)}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    successful = 0
    failed = 0
    failed_accounts = []
    
    for idx, account_id in enumerate(ACCOUNT_IDS, 1):
        print(f"\n{'#'*60}")
        print(f"Account {idx}/{len(ACCOUNT_IDS)}: {account_id}")
        print(f"{'#'*60}")
        
        try:
            # Call the scraper script with the account_id as an argument
            result = subprocess.run(
                [sys.executable, "scraper.py", str(account_id)],
                cwd="polititweet_ingest",
                capture_output=False,
                text=True
            )
            
            if result.returncode == 0:
                successful += 1
                print(f"\n[OK] Successfully fetched tweets for account {account_id}")
            else:
                failed += 1
                failed_accounts.append(account_id)
                print(f"\n[FAIL] Failed to fetch tweets for account {account_id}")
        
        except Exception as exc:
            failed += 1
            failed_accounts.append(account_id)
            print(f"\n[FAIL] Error fetching account {account_id}: {exc}")
    
    # Print final summary
    print(f"\n{'='*60}")
    print(f"FINAL SUMMARY")
    print(f"{'='*60}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total accounts processed: {len(ACCOUNT_IDS)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    
    if failed_accounts:
        print(f"\nFailed account IDs:")
        for acc_id in failed_accounts:
            print(f"  - {acc_id}")
    
    print(f"{'='*60}\n")
    
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(fetch_all_accounts())
