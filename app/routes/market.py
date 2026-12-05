import re
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

# Only allow 1-5 uppercase letters (e.g., AAPL, NVDA, BRK)
TICKER_PATTERN = re.compile(r"^[A-Z]{1,5}$")
MAX_SHARES_PER_ORDER = 10000


def validate_trade_input(symbol: str, raw_shares: str, action: str):
    if not symbol or not TICKER_PATTERN.match(symbol.upper()):
        return None, "Invalid stock ticker symbol."

    if action not in {"BUY", "SELL"}:
        return None, "Invalid trade action."

    try:
        shares = int(raw_shares)
    except (TypeError, ValueError):
        return None, "Share quantity must be a whole number."

    if shares < 1 or shares > MAX_SHARES_PER_ORDER:
        return None, f"Share quantity must be between 1 and {MAX_SHARES_PER_ORDER}."

    return shares, None