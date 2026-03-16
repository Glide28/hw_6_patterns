from __future__ import annotations
from abc import ABC, abstractmethod
import json
import logging
import os
import time
from typing import Dict
import requests

class CurrencyRateError(Exception):
    """ Исключение для ошибок получения курсов валют."""

class RateProvider(ABC):
    """ Абстракция для получения курсов валют (SOLID: DIP, ISP)."""

    @abstractmethod
    def get_rates(self, base_currency: str) -> Dict[str, float]:
        """ Возвращает словарь курсов относительно базовой валюты."""
        raise NotImplementedError

class ExchangeRateApiProvider(RateProvider):
    """ Получает курсы через внешний API (SRP: только получение данных) """

    def __init__(self, api_base_url: str = "https://api.exchangerate-api.com/v4/latest", timeout: int = 5):
        self.api_base_url = api_base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logging.getLogger(self.__class__.__name__)

    def get_rates(self, base_currency: str) -> Dict[str, float]:
        url = f"{self.api_base_url}/{base_currency}"

        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            raise CurrencyRateError(f"Не удалось получить курсы валют: {exc}") from exc
        except ValueError as exc:
            raise CurrencyRateError(f"Некорректный JSON от сервера: {exc}") from exc

        rates = data.get("rates")
        if not isinstance(rates, dict):
            raise CurrencyRateError("Ответ API не содержит корректного поля 'rates'.")

        return rates


class CachedRateProvider(RateProvider):
    """
        Паттерн Decorator:
            - пробует взять курсы из кэша;
            - если кэша нет / устарел — запрашивает от провайдера;
            - сохраняет результат в кэш;
            - возвращает курсы.
    """

    def __init__(
        self,
        wrapped_provider: RateProvider,
        cache_file: str = "exchange_rates.json",
        cache_expiry_seconds: int = 3600,
    ):
        self.wrapped_provider = wrapped_provider
        self.cache_file = cache_file
        self.cache_expiry_seconds = cache_expiry_seconds

    def get_rates(self, base_currency: str) -> Dict[str, float]:
        cached_rates = self._load_from_cache(base_currency)
        if cached_rates is not None:
            return cached_rates

        rates = self.wrapped_provider.get_rates(base_currency)
        self._save_to_cache(base_currency, rates)
        return rates

    def _load_from_cache(self, base_currency: str) -> Dict[str, float] | None:
        if not os.path.exists(self.cache_file):
            return None

        try:
            with open(self.cache_file, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError):
            return None

        timestamp = data.get("timestamp")
        cached_base = data.get("base_currency")
        rates = data.get("rates")

        if timestamp is None or cached_base != base_currency or not isinstance(rates, dict):
            return None

        if time.time() - timestamp > self.cache_expiry_seconds:
            return None

        return rates

    def _save_to_cache(self, base_currency: str, rates: Dict[str, float]) -> None:
        data = {
            "timestamp": time.time(),
            "base_currency": base_currency,
            "rates": rates,
        }

        try:
            with open(self.cache_file, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
        except OSError:
            pass