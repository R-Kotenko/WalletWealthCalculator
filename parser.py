from utils import log
import requests
from config import *


def get_eth_price():
    url = "https://api.binance.com/api/v3/ticker/price"
    params = {"symbol": "ETHUSDT"}

    response = requests.get(url, params=params)

    if response.status_code != 200:
        raise Exception(f"ETH price fetch error from Binance: {response.status_code} - {response.text}")

    return float(response.json()["price"])


def get_eth_balance(address: str):
    url = f"https://api.etherscan.io/api"
    params = {
        "module": "account",
        "action": "balance",
        "address": address,
        "tag": "latest",
        "apikey": ETHERSCAN_API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    if data["status"] != "1":
        raise Exception(f"ETH Balance Error: {data['message']}")

    eth_balance = int(data["result"]) / 1e18
    return eth_balance


def get_token_price(contract_address):
    response = requests.get(
        f"https://api.dexscreener.com/latest/dex/tokens/{contract_address}"
    )

    if response.status_code != 200:
        raise Exception(f"Error fetching price: {response.status_code}")

    data = response.json()

    if "pairs" not in data or not data["pairs"]:
        raise Exception("No pairs found for this contract.")

    return float(data["pairs"][0].get("priceUsd"))


def get_token_contracts(address: str):

    result = []

    # 1. Додаємо ETH баланс
    try:
        eth_balance = round(get_eth_balance(address), 5)
        eth_price = get_eth_price()
        if eth_balance > 0:
            result.append({
                "wallet_address": address,
                "name": "Ethereum",
                "symbol": "ETH",
                "contract_address": None,
                "token_balance": eth_balance,
                "total_usdt_token_price": round(eth_price * eth_balance, 2)
            })
    except Exception as err:
        log.warning(f"❌ ETH error for {address}: {err}")

    # 2. Додаємо ERC20 токени
    url = f"https://deep-index.moralis.io/api/v2.2/{address}/erc20"
    headers = {
        "accept": "application/json",
        "X-API-Key": MORALIS_API_KEY
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"Moralis error: {response.status_code} - {response.text}")
        return result

    tokens = response.json()

    for token in tokens:
        try:
            balance = int(token["balance"]) / (10 ** int(token["decimals"]))
            if balance > 0:
                token_price = get_token_price(token["token_address"])
                result.append({
                    "wallet_address": address,
                    "name": token["name"],
                    "symbol": token["symbol"],
                    "contract_address": token["token_address"],
                    "token_balance": balance,
                    "total_usdt_token_price": round(token_price * balance, 2)
                })
        except Exception as err:
            log.warning(f'⚠️ We are passing on a token without liquidity, a possible scam 😈 | {token["name"]} | {token["token_address"]}')
            continue

    return result



