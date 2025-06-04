import os
from datetime import datetime
import time
import pandas as pd
from parser import get_token_contracts
from utils.utils import log
from utils.dashboard import create_dashboard_interactive


def main():
    try:
        today_str = datetime.now().date().isoformat()
        folder_path = f"data/output_data/{today_str}"
        os.makedirs(folder_path, exist_ok=True)

        input_path = "data/input_data/WalletAddresses.csv"
        log.info("🔄 Data loading..")
        df_input = pd.read_csv(input_path)
        wallets = df_input['WalletAddress'].dropna().unique()

        all_results = []
        counter_wallets = 1

        for address in wallets:
            try:
                log.info(f"🔄 Work progress in research wallets: {counter_wallets}/{len(wallets)} | in line: {len(wallets) - counter_wallets}")
                log.info(f"🔄 Getting data for wallet - {address}")
                tokens = get_token_contracts(address)
                all_results.extend(tokens)
                time.sleep(0.5)
                counter_wallets += 1
            except:
                continue

        df_tokens = pd.DataFrame(all_results)
        output_path = os.path.join(folder_path, "WalletTotalTokens.csv")
        df_tokens.to_csv(output_path, index=False)

        print()
        print()
        log.success(f"✅ Saved {len(df_tokens)} records in {output_path}")

        # Генерація фінального звіту по балансах
        output_path = os.path.join(folder_path, "WalletTotalTokens.csv")
        grouped_path = os.path.join(folder_path, "WalletTotalBalance.csv")

        if not os.path.exists(output_path):
            log.error(f"❌ File not found: {output_path}")
            return

        #df_output = pd.read_csv(output_path)
        df_total = df_tokens.groupby(['chain', 'wallet_address'])['total_usdt_token_price'].sum()
        df_total = df_total.reset_index().rename(columns={'total_usdt_token_price': 'total_usdt_balance'})
        df_total.to_csv(grouped_path, index=False)

        # Запуск дашборду
        create_dashboard_interactive(df_tokens, df_total)

        log.success(
            f"✅ Balances of {len(df_total)} wallets saved successfully, total amount as of {today_str}"
            f" | {round(df_total['total_usdt_balance'].sum(), 2)} USDT"
        )

    except FileNotFoundError as e:
        log.error(f"❌ File not found: {e}")
    except pd.errors.EmptyDataError as e:
        log.error(f"❌ Empty CSV or incorrect format: {e}")
    except Exception as e:
        log.error(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()



