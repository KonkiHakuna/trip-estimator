from src.exchange_rates import fetch_exchange_rates, transform_exchange_rates


def main():
    data = fetch_exchange_rates()

    if data is not None:
        df = transform_exchange_rates(data)
        print(df.to_string(index=False))


if __name__ == "__main__":
    main()