from utils.utils import log, get_api_key_and_proxy
import requests
from config import *


def get_price_on_binance(symbol):
    url = "https://api.binance.com/api/v3/ticker/price"
    params = {"symbol": f"{symbol.upper()}USDT"}

    response = requests.get(url, params=params)

    if response.status_code != 200:
        raise Exception(f"{symbol.upper()} price fetch error from Binance: {response.status_code} - {response.text}")

    return float(response.json()["price"])


def get_native_token_balance(address, chain):
    api_key, proxy = get_api_key_and_proxy()

    headers = {
        "accept": "application/json",
        "X-API-Key": api_key
    }

    proxies = None
    if proxy:
        proxies = {
            "http": f"http://{proxy}",
            "https": f"http://{proxy}"
        }

    url_balance = f"https://deep-index.moralis.io/api/v2.2/{address}/balance?chain={chain}"
    response = requests.get(url_balance, headers=headers, proxies=proxies)
    response.raise_for_status()
    balance_data = response.json()
    balance_wei = int(balance_data.get("balance", 0))


    name, symbol = CHAIN_NATIVE_TOKENS.get(chain, ("Unknown", "NATIVE"))
    token_price = get_price_on_binance(symbol)

    balance = balance_wei / 1e18

    return {
        "wallet_address": address,
        'chain': chain,
        "name": name,
        "symbol": symbol,
        "contract_address": None,
        "scam_or_points(not liquidity)": False,
        "token_balance": balance,
        "total_usdt_token_price": round(balance * token_price, 2)
    }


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

    for chain in CHAIN_NATIVE_TOKENS.keys():
        try:
            native_token_info = get_native_token_balance(address, chain)

            if native_token_info['total_usdt_token_price'] > MIN_TOKEN_BALANCE_IN_USDT:
                result.append(native_token_info)

        except Exception as err:
            log.warning(f"❌ Error for {address}: {err}")

        url = f"https://deep-index.moralis.io/api/v2.2/{address}/erc20?chain={chain}"
        api_key, proxy = get_api_key_and_proxy()

        headers = {
            "accept": "application/json",
            "X-API-Key": api_key
        }

        proxies = None
        if proxy:
            proxies = {
                "http": f"http://{proxy}",
                "https": f"http://{proxy}"
            }

        response = requests.get(url, headers=headers, proxies=proxies)

        tokens = response.json()

        for token in tokens:
            try:
                balance = round(int(token["balance"]) / (10 ** int(token["decimals"])), 5)
            except:
                balance = int(token["balance"])

            try:
                if balance > 0:
                    total_usdt_token_price = round(get_token_price(token["token_address"]) * balance, 2)

                    if total_usdt_token_price > MIN_TOKEN_BALANCE_IN_USDT:
                        result.append({
                            "wallet_address": address,
                            'chain': chain,
                            "name": token["name"],
                            "symbol": token["symbol"],
                            "contract_address": token["token_address"],
                            "scam_or_points(not liquidity)": False,
                            "token_balance": balance,
                            "total_usdt_token_price": total_usdt_token_price
                        })
            except Exception as err:
                if SKIP_SCAM_OR_POINTS is False:
                    result.append({
                        "wallet_address": address,
                        'chain': chain,
                        "name": token["name"],
                        "symbol": token["symbol"],
                        "contract_address": token["token_address"],
                        "scam_or_points(not liquidity)": True,
                        "token_balance": balance,
                        "total_usdt_token_price": 0.0
                    })
                log.info(f'⚠️ We are passing on a token without liquidity, a possible scam 😈 | {token["name"]} | {token["token_address"]}')
                continue

    return result



