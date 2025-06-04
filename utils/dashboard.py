import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import pandas as pd
import os
from datetime import date
from utils.utils import log

def create_dashboard_interactive(df_tokens, df_total):
    try:
        # --- Крок 1: Групування токенів по гаманцю, мережі та символу ---
        df_tokens_grouped = (
            df_tokens.groupby(["wallet_address", "chain", "symbol", "token_balance"], as_index=False)["total_usdt_token_price"]
            .sum()
            .rename(columns={"total_usdt_token_price": "usdt_value"})
        )
        # Створюємо колонку "label" для зручного відображення у графіках (мережа + останні 10 символів гаманця)
        df_tokens_grouped["label"] = df_tokens_grouped["chain"] + " / " + df_tokens_grouped["wallet_address"].str[-10:]

        # Аналогічно підготовка для загального балансу
        df_total = df_total.rename(columns={"total_usdt_balance": "usdt_value"})
        df_total["label"] = df_total["wallet_address"].str[-10:]

        # --- Крок 2: Створюємо початкові графіки, щоб показати на початку і зберегти снепшоти ---
        fig_tokens = px.bar(
            df_tokens_grouped,
            x="label",
            y="usdt_value",
            color="symbol",
            title="Token Value (USDT) by Wallet & Chain",
            labels={"usdt_value": "USDT Total Price", "label": "Wallet Alias"},
            hover_data=["wallet_address", "chain", "symbol", "token_balance"]
        )

        fig_total = px.bar(
            df_total,
            x="label",
            y="usdt_value",
            color="chain",
            title="Total Wallet Balance (USDT) by Chain",
            labels={"usdt_value": "USDT Total Price", "label": "Wallet Alias"},
            hover_data=["wallet_address", "chain"]
        )

        # --- Крок 3: Збереження графіків у файл (PNG) ---
        # Створюємо папку з поточною датою у форматі YYYY-MM-DD
        today_str = date.today().strftime("%Y-%m-%d")
        output_dir = f"data/output_data/{today_str}"
        os.makedirs(output_dir, exist_ok=True)  # створюємо папку, якщо її нема

        # Зберігаємо графіки у PNG за допомогою kaleido (переконайтеся, що kaleido встановлений: pip install kaleido)
        fig_tokens.write_image(f"{output_dir}/token_chart.png", width=1200, height=600, engine="kaleido")
        fig_total.write_image(f"{output_dir}/total_chart.png", width=1200, height=600, engine="kaleido")

        # --- Крок 4: Отримуємо унікальні значення для фільтрів ---
        unique_chains = sorted(df_tokens_grouped["chain"].unique())  # всі мережі
        unique_wallets = sorted(df_tokens_grouped["wallet_address"].unique())  # всі гаманці
        unique_tokens = sorted(df_tokens_grouped["symbol"].unique())  # всі символи токенів

        # --- Крок 5: Ініціалізуємо Dash App ---
        app = dash.Dash(__name__)
        app.title = "Wallet Dashboard"

        # --- Крок 6: Описуємо лейаут сторінки ---
        app.layout = html.Div([
            html.H1("Wallet Balances Overview"),

            # Фільтр за мережею
            html.Div([
                html.Label("Filter by Chain:"),
                dcc.Dropdown(
                    options=[{"label": ch, "value": ch} for ch in unique_chains],
                    multi=True,  # можна вибирати кілька
                    id="chain-filter"
                ),
            ], style={"width": "32%", "display": "inline-block"}),

            # Фільтр за гаманцем
            html.Div([
                html.Label("Filter by Wallet:"),
                dcc.Dropdown(
                    options=[{"label": w[-10:], "value": w} for w in unique_wallets],  # показуємо останні 10 символів
                    multi=True,
                    id="wallet-filter"
                ),
            ], style={"width": "32%", "display": "inline-block", "marginLeft": "2%"}),

            # Фільтр за символом токену
            html.Div([
                html.Label("Filter by Tokens:"),
                dcc.Dropdown(
                    options=[{"label": t, "value": t} for t in unique_tokens],
                    value=[],
                    multi=True,
                    id="token-filter"
                ),
            ], style={"width": "32%", "display": "inline-block", "marginLeft": "2%"}),

            # Графіки з початковими даними
            dcc.Graph(id="token-chart", figure=fig_tokens),
            dcc.Graph(id="total-chart", figure=fig_total)
        ])

        # --- Крок 7: Callback для оновлення графіків при виборі фільтрів ---
        @app.callback(
            [Output("token-chart", "figure"),
             Output("total-chart", "figure")],
            [Input("chain-filter", "value"),
             Input("wallet-filter", "value"),
             Input("token-filter", "value")
             ]
        )
        def update_charts(selected_chains, selected_wallets, selected_tokens):
            # Копіюємо груповані дані для фільтрації
            df_tokens_filt = df_tokens_grouped.copy()
            df_total_filt = df_total.copy()

            # Фільтруємо за мережею, якщо вибрана
            if selected_chains:
                df_tokens_filt = df_tokens_filt[df_tokens_filt["chain"].isin(selected_chains)]
                df_total_filt = df_total_filt[df_total_filt["chain"].isin(selected_chains)]

            # Фільтруємо за гаманцем, якщо вибраний
            if selected_wallets:
                df_tokens_filt = df_tokens_filt[df_tokens_filt["wallet_address"].isin(selected_wallets)]
                df_total_filt = df_total_filt[df_total_filt["wallet_address"].isin(selected_wallets)]

            # Фільтруємо за токеном, якщо вибрано
            if selected_tokens:
                df_tokens_filt = df_tokens_filt[df_tokens_filt["symbol"].isin(selected_tokens)]


            # Створюємо оновлені графіки за відфільтрованими даними
            fig_tokens = px.bar(
                df_tokens_filt,
                x="label",
                y="usdt_value",
                color="symbol",
                title="Token Value (USDT) by Wallet & Chain",
                labels={"usdt_value": "USDT Total Price", "label": "Wallet Alias"},
                hover_data=["wallet_address", "chain", "symbol", "token_balance"]
            )

            fig_total = px.bar(
                df_total_filt,
                x="label",
                y="usdt_value",
                color="chain",
                title="Total Wallet Balance (USDT) by Chain",
                labels={"usdt_value": "USDT Total Price", "label": "Wallet Alias"},
                hover_data=["wallet_address", "chain"]
            )

            # Повертаємо оновлені графіки
            return fig_tokens, fig_total

        log.info("✅ Dash server running at http://127.0.0.1:8050")
        app.run(debug=True)

    except Exception as err:
        log.warning(f"❌ Error when creating Dash dashboard - {err}")