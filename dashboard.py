import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


def create_dashbord(df_tokens, df_total):
    # === Читання даних ===
    # df_tokens = pd.read_csv("data/output_data/2025-06-03/WalletTotalTokens.csv")
    # df_total = pd.read_csv("data/output_data/2025-06-03/WalletTotalBalance.csv")

    # === Групування токенів по мережі + гаманцю ===
    df_tokens_grouped = (
        df_tokens.groupby(["wallet_address", "chain", "symbol"], as_index=False)["total_usdt_token_price"]
        .sum()
        .rename(columns={"total_usdt_token_price": "usdt_value"})
    )
    df_tokens_grouped["label"] = df_tokens_grouped["chain"] + " / " + df_tokens_grouped["wallet_address"].str[-10:]

    # === Обробка загального балансу ===
    df_total["label"] = df_total["chain"] + " / " + df_total["wallet_address"].str[-10:]
    df_total = df_total.rename(columns={"total_usdt_balance": "usdt_value"})

    # === Створення графіків у стовпчик ===
    fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(16, 10), sharex=False)

    # Графік 1: Вартість токенів
    sns.barplot(
        data=df_tokens_grouped,
        x="label",
        y="usdt_value",
        hue="symbol",
        ax=axes[0],
        palette="deep",
        errorbar=None
    )
    axes[0].set_title("💰 Token Value (USDT) by Wallet & Chain")
    axes[0].set_xlabel("Chain / Wallet")
    axes[0].set_ylabel("USDT Value")
    axes[0].tick_params(axis='x', rotation=45)

    # Графік 2: Загальний баланс
    sns.barplot(
        data=df_total,
        x="label",
        y="usdt_value",
        hue="chain",
        ax=axes[1],
        palette="deep",
        errorbar=None
    )
    axes[1].set_title("💼 Total Wallet Balance (USDT) by Chain")
    axes[1].set_xlabel("Chain / Wallet")
    axes[1].set_ylabel("USDT Value")
    axes[1].tick_params(axis='x', rotation=45)

    # Заголовок і відступи
    fig.suptitle("📊 Wallet Balances Overview by Chain", fontsize=18)
    plt.tight_layout(rect=[0, 0, 1, 0.95])

    plt.savefig("data/output_data/2025-06-03/.png", dpi=300)

