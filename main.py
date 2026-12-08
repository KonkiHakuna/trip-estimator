from src.exchange_rates import (
    fetch_exchange_rates,
    transform_exchange_rates,
    get_exchange_rate
)
from src.calculator import convert_currency


def main():
    data = fetch_exchange_rates()

    if data is None:
        return

    df = transform_exchange_rates(data)

    source_rate = get_exchange_rate("EUR", df)
    target_rate = get_exchange_rate("PLN", df)

    amount = 100
    converted_amount = convert_currency(
        amount,
        source_rate,
        target_rate
    )

    print(f"{amount} EUR = {converted_amount:.2f} PLN")


if __name__ == "__main__":
    main()