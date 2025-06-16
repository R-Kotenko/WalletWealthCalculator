import os
from datetime import datetime
import time
import pandas as pd
from parser import get_wallet_token_balances
from utils.utils import log
from utils.dashboard import create_dashboard_interactive


def main():
    try:
        today_str_date = datetime.now().date().isoformat()
        folder_path = f"data/output_data/{today_str_date}"
        os.makedirs(folder_path, exist_ok=True)

        input_path = "data/input_data/WalletAddresses.csv"
        log.info("🔄 Data loading..")
        df_input = pd.read_csv(input_path)
        wallets = df_input['WalletAddress'].dropna().unique()

        all_tokens_list = []
        counter_wallets = 1

        for address in wallets:
            try:
                log.info(f"🔄 Work progress in research wallets: {counter_wallets}/{len(wallets)} | in line: {len(wallets) - counter_wallets}")
                log.info(f"🔄 Getting data for wallet - {address}")
                tokens = get_wallet_token_balances(address)
                all_tokens_list.extend(tokens)
                time.sleep(1)
                counter_wallets += 1
            except:
                continue

        df_tokens = pd.DataFrame(all_tokens_list)
        output_path = os.path.join(folder_path, "WalletTotalTokens.csv")
        df_tokens.to_csv(output_path, index=False)

        if len(df_tokens) > 0:
            time.sleep(1)
            print()
            print()
            log.success(f"✅ Saved {len(df_tokens)} records in {output_path}")

            tokens_path = os.path.join(folder_path, "WalletTotalTokens.csv")
            total_path = os.path.join(folder_path, "WalletTotalBalance.csv")

            if not os.path.exists(tokens_path):
                log.error(f"❌ File not found: {tokens_path}")
                return

            df_total = df_tokens.groupby(['chain', 'wallet_address'])['total_usdt_token_price'].sum().round(2)
            df_total = df_total.reset_index().rename(columns={'total_usdt_token_price': 'total_usdt_balance'})
            df_total.to_csv(total_path, index=False)
            log.success(
                f"✅ Balances of {len(df_total)} wallets saved successfully, total amount as of {today_str_date}"
                f" | {round(df_total['total_usdt_balance'].sum(), 2)} USDT"
            )
            print()

            create_dashboard_interactive(df_tokens, df_total)

        else:
            time.sleep(1)
            print()
            print()
            log.warning(f"⚠️⚠️⚠️ Tokens were not found on any of the {len(df_tokens)} specified wallets. Please add more wallet addresses and restart the application..")

    except FileNotFoundError as err:
        log.error(f"❌ File not found: {err}")
    except pd.errors.EmptyDataError as err:
        log.error(f"❌ Empty CSV or incorrect format: {err}")
    except Exception as err:
        log.error(f"❌ Unexpected error: {err}")

if __name__ == "__main__":
    main()



