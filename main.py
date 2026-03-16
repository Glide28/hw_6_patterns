from converters import (
    CachedRateProvider,
    Currency,
    CurrencyConverterService,
    CurrencyRateError,
    ExchangeRateApiProvider,
)

def read_amount() -> float:
    """ Ввод и проверка суммы в USD."""
    raw_value = input("Введите значение в USD:\n").strip()

    try:
        amount = float(raw_value)
    except ValueError as exc:
        raise ValueError("Нужно ввести число.") from exc

    if amount < 0:
        raise ValueError("Сумма не может быть отрицательной.")
    return amount

def main() -> None:
    try:
        amount = read_amount()

        provider = CachedRateProvider(ExchangeRateApiProvider())
        converter = CurrencyConverterService(provider)

        print(f"{amount} USD to RUB: {converter.convert(amount, Currency.USD, Currency.RUB):.2f}")
        print(f"{amount} USD to EUR: {converter.convert(amount, Currency.USD, Currency.EUR):.2f}")
        print(f"{amount} USD to GBP: {converter.convert(amount, Currency.USD, Currency.GBP):.2f}")
        print(f"{amount} USD to CNY: {converter.convert(amount, Currency.USD, Currency.CNY):.2f}")

    except (ValueError, CurrencyRateError) as error:
        print(f"Ошибка: {error}")


if __name__ == "__main__":
    main()