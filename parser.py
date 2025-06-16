import time
from utils.utils import log, get_api_key_and_proxy
import requests
from config import *


# Отримуємо ціну нативного токену
def get_native_token_price(symbol):
    url = "https://api.binance.com/api/v3/ticker/price"
    params = {"symbol": f"{symbol.upper()}USDT"}

    response = requests.get(url, params=params)

    if response.status_code != 200:
        raise Exception(f"{symbol.upper()} price fetch error from Binance: {response.status_code} - {response.text}")

    return float(response.json()["price"])


# Отримуємо ціну токену erc20
def get_erc20_token_price(contract_address):
    response = requests.get(
        f"https://api.dexscreener.com/latest/dex/tokens/{contract_address}"
    )

    if response.status_code != 200:
        raise Exception(f"Error fetching price: {response.status_code}")

    data = response.json()

    if "pairs" not in data or not data["pairs"]:
        raise Exception("No pairs found for this contract.")

    return float(data["pairs"][0].get("priceUsd"))


# Отримуємо баланс нативного токену
def get_native_token_balance(address, chain, attempt_num=1):
    name, symbol = CHAIN_NATIVE_TOKENS.get(chain, ("Unknown", "NATIVE"))

    log.info(f"{address} | {chain} | {symbol} | attempt_num - {attempt_num} | Get the balance of the native token")

    try:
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

        token_price = get_native_token_price(symbol)

        balance = balance_wei / 1e18

        return {
            "wallet_address": address,
            'chain': chain,
            "name": name,
            "symbol": symbol,
            "contract_address": None,
            "scam_or_points(not liquidity)": False,
            "token_balance": round(balance, 6),
            "total_usdt_token_price": round(balance * token_price, 2)
        }


    except Exception as err:
        log.warning(f"❌ Error for {address} | {chain} | attempt - {attempt_num}: {err}")

        if attempt_num < 3:
            time.sleep(1)
            return get_native_token_balance(address, chain, attempt_num + 1)

        raise RuntimeError(f"🛑 Failed to get balance for {address} on {chain} after {attempt_num} attempts") from err


# Отримуємо баланс токену erc20
def get_erc20_token_balances(address, chain, attempt_num=1):

    log.info(f"{address} | {chain} | attempt_num - {attempt_num} | Get the balance of the ERC20 tokens")

    try:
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

        url = f"https://deep-index.moralis.io/api/v2.2/{address}/erc20?chain={chain}"
        response = requests.get(url, headers=headers, proxies=proxies)
        response.raise_for_status()

        tokens = response.json()
        result = []

        for token in tokens:
            try:
                decimals = int(token.get("decimals", 18))
                balance_raw = int(token.get("balance", 0))
                balance = round(balance_raw / (10 ** decimals), 6)
            except Exception as e:
                log.warning(f"⚠️ Error parsing balance for token {token.get('symbol')} | {e}")
                balance = 0

            if balance > 0:
                try:
                    price = get_erc20_token_price(token["token_address"])
                    total_usdt_token_price = round(price * balance, 2)

                    if total_usdt_token_price > MIN_TOKEN_BALANCE_IN_USDT:
                        result.append({
                            "wallet_address": address,
                            "chain": chain,
                            "name": token.get("name"),
                            "symbol": token.get("symbol"),
                            "contract_address": token.get("token_address"),
                            "scam_or_points(not liquidity)": False,
                            "token_balance": balance,
                            "total_usdt_token_price": total_usdt_token_price
                        })

                except Exception:
                    # Token має баланс, але немає ціни -> можливо скам/відсутня ліквідність
                    if not SKIP_SCAM_OR_POINTS:
                        result.append({
                            "wallet_address": address,
                            "chain": chain,
                            "name": token.get("name"),
                            "symbol": token.get("symbol"),
                            "contract_address": token.get("token_address"),
                            "scam_or_points(not liquidity)": True,
                            "token_balance": balance,
                            "total_usdt_token_price": 0.0
                        })
                    log.info(f'⚠️ Passing token without liquidity, possibly scam 😈 | {token.get("name")} | {token.get("token_address")}')

        return result

    except Exception as err:
        log.warning(f"❌ Error fetching ERC20 tokens for {address} | {chain} | Attempt {attempt_num} | {err}")
        if attempt_num < 3:
            time.sleep(1)
            return get_erc20_token_balances(address, chain, attempt_num + 1)
        raise RuntimeError(f"🛑 Failed to fetch ERC20 tokens for {address} on {chain} after 3 attempts") from err


# Генеруємо список всіх доступних токенів на гаманці у пітримуваних мережах
def get_wallet_token_balances(address: str) -> list:
    result = []

    for chain in CHAIN_NATIVE_TOKENS.keys():
        # 1. Native token
        try:
            native_token_info = get_native_token_balance(address, chain)
            if native_token_info["total_usdt_token_price"] > MIN_TOKEN_BALANCE_IN_USDT:
                result.append(native_token_info)
        except Exception as e:
            log.warning(f"❌ Error getting native token for {address} on {chain} | {e}")
            continue

        # 2. ERC20 tokens
        try:
            erc20_tokens = get_erc20_token_balances(address, chain)
            if erc20_tokens:
                result.extend(erc20_tokens)
        except Exception as e:
            log.warning(f"❌ Error getting ERC20 tokens for {address} on {chain} | {e}")
            continue

    return result




