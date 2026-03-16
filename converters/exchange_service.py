from .currency import Currency
from .rate_provider import RateProvider, CurrencyRateError

class CurrencyConverterService:
    """ Конвертация валют."""

    def __init__(self, rate_provider: RateProvider):
        self.rate_provider = rate_provider

    def convert(self, amount: float, from_currency: Currency, to_currency: Currency) -> float:
        if amount < 0:
            raise ValueError("Сумма не может быть отрицательной.")

        if from_currency == to_currency:
            return amount

        rates = self.rate_provider.get_rates(from_currency.value)

        if to_currency.value not in rates:
            raise CurrencyRateError(
                f"Для валюты {to_currency.value} курс недоступен."
            )
        return amount * rates[to_currency.value]