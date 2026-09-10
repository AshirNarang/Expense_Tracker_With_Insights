from decimal import Decimal, ROUND_HALF_UP

import requests
import streamlit as st


# ============================================================
# CURRENCY CONFIGURATION
# ============================================================

CURRENCIES = {
    "INR": {
        "name": "Indian Rupee",
        "symbol": "₹",
    },
    "USD": {
        "name": "US Dollar",
        "symbol": "$",
    },
    "EUR": {
        "name": "Euro",
        "symbol": "€",
    },
    "GBP": {
        "name": "British Pound",
        "symbol": "£",
    },
}


DEFAULT_CURRENCY = "INR"

API_URL = "https://api.frankfurter.dev/v2/rate"


# ============================================================
# CURRENCY INFORMATION
# ============================================================

def get_currency_symbol(currency="INR"):
    """
    Return the symbol for a currency.

    Example:
        get_currency_symbol("USD")
        -> "$"
    """

    currency = str(currency).upper()

    if currency not in CURRENCIES:
        currency = DEFAULT_CURRENCY

    return CURRENCIES[currency]["symbol"]


def get_currency_name(currency="INR"):
    """
    Return the full currency name.
    """

    currency = str(currency).upper()

    if currency not in CURRENCIES:
        currency = DEFAULT_CURRENCY

    return CURRENCIES[currency]["name"]


# ============================================================
# LIVE EXCHANGE RATE API
# ============================================================

@st.cache_data(ttl=3600, show_spinner=False)
def get_exchange_rate(from_currency, to_currency):
    """
    Fetch the latest exchange rate from Frankfurter.

    The result is cached for 1 hour so we don't repeatedly
    call the API while Streamlit reruns the application.
    """

    from_currency = str(from_currency).upper()
    to_currency = str(to_currency).upper()

    # Same currency = no conversion required.
    if from_currency == to_currency:
        return Decimal("1")

    if from_currency not in CURRENCIES:
        raise ValueError(
            f"Unsupported source currency: {from_currency}"
        )

    if to_currency not in CURRENCIES:
        raise ValueError(
            f"Unsupported target currency: {to_currency}"
        )

    url = f"{API_URL}/{from_currency}/{to_currency}"

    try:

        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        rate = data.get("rate")

        if rate is None:
            raise ValueError(
                "Exchange rate was not returned by the API."
            )

        return Decimal(str(rate))

    except requests.RequestException as e:

        raise RuntimeError(
            "Unable to reach the exchange-rate service."
        ) from e


# ============================================================
# CURRENCY CONVERSION
# ============================================================

def convert_currency(
    amount,
    from_currency="INR",
    to_currency="INR"
):
    """
    Convert an amount using the latest exchange rate.
    """

    amount = Decimal(str(amount))

    rate = get_exchange_rate(
        from_currency,
        to_currency
    )

    converted = amount * rate

    return converted.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


# ============================================================
# FORMAT CURRENCY
# ============================================================

def format_currency(
    amount,
    currency="INR",
    convert_from="INR"
):
    """
    Convert and format an amount.

    Example:

        format_currency(1000, "INR")
        -> ₹1,000.00

        format_currency(1000, "USD")
        -> $10.XX
    """

    currency = str(currency).upper()

    if currency not in CURRENCIES:
        currency = DEFAULT_CURRENCY

    converted_amount = convert_currency(
        amount,
        from_currency=convert_from,
        to_currency=currency
    )

    symbol = get_currency_symbol(currency)

    return f"{symbol}{converted_amount:,.2f}"


# ============================================================
# CURRENCY LABEL
# ============================================================

def currency_label(currency="INR"):
    """
    Return a compact currency label.

    Example:
        ₹ INR
        $ USD
    """

    currency = str(currency).upper()

    if currency not in CURRENCIES:
        currency = DEFAULT_CURRENCY

    return (
        f"{get_currency_symbol(currency)} "
        f"{currency}"
    )