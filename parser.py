import time
from datetime import datetime
import requests
import pandas as pd

MORALIS_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJub25jZSI6IjcyMWUxOWY1LWVmNzYtNGY3ZC1hYzdmLTc3M2ZhNjlkNDhmMiIsIm9yZ0lkIjoiNDExNjY3IiwidXNlcklkIjoiNDIzMDQ4IiwidHlwZUlkIjoiZDc1NzdlMGQtNThjOC00M2NiLWI3ZTUtNzAyZmM1M2FkMGNlIiwidHlwZSI6IlBST0pFQ1QiLCJpYXQiOjE3Mjg4OTc4MTYsImV4cCI6NDg4NDY1NzgxNn0.02DSNQQH19emiJfqAOzIieEktyDYe2Ld7iNHA8GnXq8"



def get_token_price(contract_address):
    response = requests.get(
        f"https://api.dexscreener.com/latest/dex/tokens/{contract_address}",
        headers={},
    )

    # Перевірка статусу відповіді
    if response.status_code != 200:
        raise Exception(f"Error fetching data: {response.status_code}")

    data = response.json()
    print(data)

    if "pairs" not in data or not data["pairs"]:
        raise Exception("No pairs found for this contract address.")

    return float(data["pairs"][0].get("priceUsd"))


def get_token_contracts(address: str):
    url = f"https://deep-index.moralis.io/api/v2.2/{address}/erc20"
    headers = {
        "accept": "application/json",
        "X-API-Key": MORALIS_API_KEY
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        return f"Error: {response.status_code} - {response.text}"

    tokens = response.json()

    # Повертаємо список тільки з контрактами токенів з ненульовим балансом
    result = []
    for token in tokens:
        balance = int(token["balance"]) / (10 ** int(token["decimals"]))
        if balance > 0:
            try:
                result.append({
                    "wallet_address": address,
                    "name": token["name"],
                    "symbol": token["symbol"],
                    "contract_address": token["token_address"],
                    "token_balance": balance,
                    "total_usdt_token_price": get_token_price(token["token_address"]) * balance
                })
            except Exception as err:
                continue

    return result


input_path = "data/input_data/WalletAddresses.csv"
df = pd.read_csv(input_path)
wallets = df['WalletAddress'].dropna().unique()

all_results = []

for address in wallets:
    tokens = get_token_contracts(address)
    all_results.extend(tokens)
    time.sleep(0.3)  # обережність щодо rate limit

# --- Збереження результатів ---
output_df = pd.DataFrame(all_results)
output_path = f"data/output_data/WalletTokens-{datetime.now().date().isoformat()}.csv"
output_df.to_csv(output_path, index=False)

print(f"✅ Збережено {len(output_df)} записів у {output_path}")