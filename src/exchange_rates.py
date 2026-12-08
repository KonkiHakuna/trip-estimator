import requests
import pandas as pd


def fetch_exchange_rates():
    # Fetch the latest exchange rates from the NBP API.
    try:
        response = requests.get(
            "https://api.nbp.pl/api/exchangerates/tables/A/?format=json",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        print(e)
        return None


def transform_exchange_rates(data):
    # Transform the nested JSON into a normalized exchange rate table.
    df = pd.DataFrame(data[0]["rates"])
    df["date"] = data[0]["effectiveDate"]
    df = df.rename(columns={"mid": "rate_pln"})

    return df[["date", "code", "currency", "rate_pln"]]