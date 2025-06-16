<p align="center">
  <img src="data/Screenshot/cover.png" alt="WalletWealthCalculator Cover" width="700"/>
</p>

# 🌐 Language / Мова

- 🇺🇦 [Українська](#-walletwealthcalculator-українська-версія)
- 🇬🇧 [English](#-walletwealthcalculator-english-version)

---
# 💰 WalletWealthCalculator (Українська версія)

### 🔍 Твій особистий сканер багатства у Web3

WalletWealthCalculator - це інструмент аналітики, який збирає актуальні дані про баланси токенів у всіх ключових EVM-мережах (Ethereum, Polygon, BNB Chain, Arbitrum, Base, Linea тощо) й виводить результат у зрозумілому та візуалізованому форматі.

> ⚙️ *Побудовано з акцентом на масштабування, кастомізацію, автоматизацію і практичне застосування для криптоаналітиків, ресерчерів і трейдерів.*

## 🔥 Чому це важливо?
* Веб3 - це дані, маєш дані - забираєш ліквідність
* Токени, поінти, ліквідність, мультимережевий трекінг - все в одному місці.
* Збираєш дані, приймаєш рішення, випереджаєш ринок.

## ⚡ Швидкий старт

### 1. Додай адреси гаманців
* У файлі data/input_data/WalletAddresses.csv додай адреси в колонку WalletAddress.

### 2. Налаштуй config.py під себе:

| Параметр                    | Опис                                                                                                                                                   |
| --------------------------- |--------------------------------------------------------------------------------------------------------------------------------------------------------|
| `SKIP_SCAM_OR_POINTS`       | `True` — ігнорувати токени без ліквідності. `False` — враховувати також поінти, бонуси та інше. Наприклад Linea LXP. ⚠️Обережно може бути багато СКАМУ 😈 |
| `MIN_TOKEN_BALANCE_IN_USDT` | Мінімальне значення токену в USDT для фільтрації шуму (рекомендовано 0.1).                                                                             |

### 3. Налаштуй доступ до Moralis API
* Отримай ключі: Moralis API

Структура:

```python
MORALIS_API_KEYS = [
    {
        "api_key": "API_KEY_1",
        "proxy": None  # або "логін:пароль@хост:порт"
    },
    ...
]
```
### 🔄 Для обробки >50 гаманців краще:

* Додати декілька API-ключів(використовуй різні акаунти та [проксі](https://proxy-seller.com/ua/?partner=YC23HHK45CN1HK))

* Або купити Moralis Premium

### 4. Оберіть мережі
```python
CHAIN_NATIVE_TOKENS = {
    "eth": ("Ethereum", "ETH"),
    #"polygon": ("Polygon", "MATIC"),
    "bsc": ("BNB Chain", "BNB"),
    # "avalanche": ("Avalanche", "AVAX"),
    # "fantom": ("Fantom", "FTM"),
    #"arbitrum": ("Arbitrum", "ETH"),
    # "optimism": ("Optimism", "ETH"),
    "base": ("Base", "ETH"),
    #"linea": ("Linea", "ETH"),
}
```
### 💡 Не використовуєш мережу - коментуй, щоб зекономити запити та ресурси.

## 🚀 Запуск
### 1. Встанови залежності:
```bash
pip install -r requirements.txt
```
### 2. Запусти скрипт:
```bash
python main.py
```

## 📂 Структура результатів
Після запуску створиться папка з поточною датою (data/output_data/2025-06-13) та наступними файлами:

### 1. ```WalletTotalTokens.csv```
Детальна інформація по кожному токену в кожній мережі:
```
wallet_address, chain, name, symbol, contract_address, scam_or_points, token_balance, total_usdt_token_price
```
### 2. ``` WalletTotalBalance.csv```
Загальний баланс гаманців у USDT по мережах:
```
chain, wallet_address, total_usdt_balance
```
### 3. 📊 Інтерактивна аналітика

<p align="center">
  <img src="data/Screenshot/chart_exemple.png" alt="Chart Example"/>
</p>

Відкрий:

```http://127.0.0.1:8050/``` *після збору даних

<p align="center">
  <img src="data/Screenshot/dash_is_running.png" alt="Chart Example"/>
</p>

> Тут доступні 2 графіки з фільтрами за мережею, токеном та адресою:
* > token_chart.png - баланс по кожному токену, з поточною вартістю
* > total_chart.png - загальний баланс в USDT

## 🧠 Проєктна структура

```
WalletWealthCalculator
├── .gitignore
├── README.md
├── config.py
├── data
│   ├── input_data
│   │   └── WalletAddresses.csv
│   └── output_data    # Для прикладу
│       ├── 2025-06-04
│       │   ├── WalletTotalBalance.csv
│       │   ├── WalletTotalTokens.csv
│       │   ├── token_chart.png
│       │   └── total_chart.png
│       ├── 2025-06-12
│       │   ├── WalletTotalBalance.csv
│       │   ├── WalletTotalTokens.csv
│       │   ├── token_chart.png
│       │   └── total_chart.png
│       └── 2025-06-13
│           ├── WalletTotalBalance.csv
│           ├── WalletTotalTokens.csv
│           ├── token_chart.png
│           └── total_chart.png
├── logs
│   └── logger.log
├── main.py
├── parser.py
├── requirements.txt
└── utils
    ├── dashboard.py
    └── utils.py
```
## 🤝 Хочеш більше?

### Маєш ідеї для:

* прямої інтеграції з базами даних

* трекінгу PnL, створення airdrop або снайпер ботів

* аналітики соцмереж (Twitter/Telegram/Discord), або окремих коллерів

* автоматизованої торгівлі чи арбітражу

### Пиши мені 👉 [@Silver_Core](https://t.me/Silver_Core)
> 🧠 Відкритий до колаборацій, технічних завдань, фрілансу та хакатонів.

### 🙏 Дякую, що дочитав
> Сподіваюсь, WalletWealthCalculator буде надійним інструментом на шляху до твоєї Life Change історії.

---
# 💰 WalletWealthCalculator (English version)

### 🔍 Your Personal Wealth Scanner in Web3

WalletWealthCalculator is an analytics tool that collects up-to-date token balance data across all major EVM networks (Ethereum, Polygon, BNB Chain, Arbitrum, Base, Linea, etc.) and presents the results in a clear and visualized format.

> ⚙️ *Built with scalability, customization, automation, and practical use in mind — for crypto analysts, researchers, and traders.*

## 🔥 Why It Matters

* Web3 is data — if you have the data, you capture the liquidity.
* Tokens, points, liquidity, multi-chain tracking — all in one place.
* Gather insights, make decisions, beat the market.

## ⚡ Quick Start

### 1. Add Wallet Addresses

* Open `data/input_data/WalletAddresses.csv` and add addresses under the `WalletAddress` column.

### 2. Customize `config.py`:

| Parameter                   | Description                                                                                                                                 |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------|
| `SKIP_SCAM_OR_POINTS`      | `True` — ignore tokens with no liquidity. `False` — include points, bonuses, etc. (e.g., Linea LXP). ⚠️ May include a lot of SCAM 😈        |
| `MIN_TOKEN_BALANCE_IN_USDT`| Minimum token value in USDT to filter out noise (recommended: 0.1).                                                                          |

### 3. Setup Moralis API Access

* Get your API keys: [Moralis API](https://moralis.io/)

Structure:

```python
MORALIS_API_KEYS = [
    {
        "api_key": "API_KEY_1",
        "proxy": None  # or "user:pass@host:port"
    },
    ...
]
```

### 🔄 To process >50 wallets efficiently:

* Add multiple API keys (use different accounts + [proxies](https://proxy-seller.com/en/?partner=YC23HHK45CN1HK))
* Or get Moralis Premium

### 4. Choose networks:

```python
CHAIN_NATIVE_TOKENS = {
    "eth": ("Ethereum", "ETH"),
    #"polygon": ("Polygon", "MATIC"),
    "bsc": ("BNB Chain", "BNB"),
    # "avalanche": ("Avalanche", "AVAX"),
    # "fantom": ("Fantom", "FTM"),
    #"arbitrum": ("Arbitrum", "ETH"),
    # "optimism": ("Optimism", "ETH"),
    "base": ("Base", "ETH"),
    #"linea": ("Linea", "ETH"),
}
```

### 💡 Don’t use a chain? Comment it out to save requests and resources.

## 🚀 Run

### 1. Install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Launch the script:
```bash
python main.py
```

## 📂 Output Structure

After running, a folder with the current date will be created in `data/output_data/2025-06-13` with the following files:

### 1. `WalletTotalTokens.csv`
Detailed info per token and chain:
```
wallet_address, chain, name, symbol, contract_address, scam_or_points, token_balance, total_usdt_token_price
```

### 2. `WalletTotalBalance.csv`
Total wallet balances per chain in USDT:
```
chain, wallet_address, total_usdt_balance
```

### 3. 📊 Interactive Dashboard

<p align="center">
  <img src="data/Screenshot/chart_exemple.png" alt="Chart Example"/>
</p>

Open:
```
http://127.0.0.1:8050/
```

<p align="center">
  <img src="data/Screenshot/dash_is_running.png" alt="Chart Example"/>
</p>

> You'll see 2 filterable charts by chain, token, and address:
* > `token_chart.png` — token balances with current value
* > `total_chart.png` — total wallet value in USDT

## 🧠 Project Structure

```
WalletWealthCalculator
├── .gitignore
├── README.md
├── config.py
├── data
│   ├── input_data
│   │   └── WalletAddresses.csv
│   └── output_data
│       ├── 2025-06-04
│       ├── 2025-06-12
│       └── 2025-06-13
├── logs
│   └── logger.log
├── main.py
├── parser.py
├── requirements.txt
└── utils
    ├── dashboard.py
    └── utils.py
```

## 🤝 Want More?

### Ideas for:

* direct integration with databases
* PnL tracking, airdrop or sniper bots
* social media analytics (Twitter / Telegram / Discord) or wallet labeling
* automated trading or arbitrage

### Contact me 👉 [@Silver_Core](https://t.me/Silver_Core)

> 🧠 Open for collaborations, technical gigs, freelance work, and hackathons.

### 🙏 Thanks for Reading

> Hope WalletWealthCalculator becomes your go-to **Life-Changer** tool in crypto.

