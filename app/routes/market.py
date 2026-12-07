import re
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import PortfolioItem, Transaction
from app.services.market_api import MarketDataService

market_bp = Blueprint("market", __name__)
market_service = MarketDataService()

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


@market_bp.route("/market")
@login_required
def market():
    return render_template("market/market.html")


@market_bp.route("/market/search", methods=["GET", "POST"])
@login_required
def search():
    query = request.args.get("q") or request.args.get("symbol")
    if query:
        query = query.strip().upper()
        if TICKER_PATTERN.match(query):
            return redirect(url_for("market.stock_detail", symbol=query))
    return redirect(url_for("market.market"))


@market_bp.route("/market/trade", methods=["GET", "POST"])
@market_bp.route("/market/trade/<symbol>", methods=["GET", "POST"])
@login_required
def trade(symbol=None):
    if symbol:
        return redirect(url_for("market.stock_detail", symbol=symbol))
    return redirect(url_for("market.market"))


# --- REPLACE YOUR OLD stock_detail ROUTE WITH THIS ONE ---
@market_bp.route("/market/stock/<symbol>", methods=["GET", "POST"])
@login_required
def stock_detail(symbol):
    symbol = symbol.upper()
    quote = market_service.get_quote(symbol)

    if not quote:
        flash(f"Could not fetch market data for ticker '{symbol}'.", "danger")
        return redirect(url_for("market.market"))

    # Fetch the user's current holding for this stock
    holding = PortfolioItem.query.filter_by(
        user_id=current_user.id, ticker_symbol=symbol
    ).first()

    if request.method == "POST":
        action = request.form.get("action", "").upper()
        raw_shares = request.form.get("shares", "0")

        shares, error = validate_trade_input(symbol, raw_shares, action)
        if error:
            flash(error, "danger")
            return redirect(url_for("market.stock_detail", symbol=symbol))

        total_cost = shares * quote.current_price

        if action == "BUY":
            if current_user.cash_balance < total_cost:
                flash("Insufficient cash balance to complete this purchase.", "danger")
                return redirect(url_for("market.stock_detail", symbol=symbol))

            current_user.update_balance(-total_cost)

            if holding:
                total_shares = holding.quantity + shares
                total_cost_basis = (holding.quantity * holding.average_buy_price) + total_cost
                holding.average_buy_price = total_cost_basis / total_shares
                holding.quantity = total_shares
            else:
                new_item = PortfolioItem(
                    user_id=current_user.id,
                    ticker_symbol=symbol,
                    quantity=shares,
                    average_buy_price=quote.current_price
                )
                db.session.add(new_item)

        elif action == "SELL":
            if not holding or holding.quantity < shares:
                flash("You do not own enough shares to sell this quantity.", "danger")
                return redirect(url_for("market.stock_detail", symbol=symbol))

            holding.quantity -= shares
            current_user.update_balance(total_cost)

            if holding.quantity == 0:
                db.session.delete(holding)

        tx = Transaction(
            user_id=current_user.id,
            ticker_symbol=symbol,
            transaction_type=action,
            shares=shares,
            price_per_share=quote.current_price
        )
        db.session.add(tx)
        db.session.commit()

        flash(f"Successfully executed {action} order for {shares} share(s) of {symbol}!", "success")
        return redirect(url_for("dashboard.index"))

    return render_template(
        "market/stock_detail.html", 
        stock=quote, 
        quote=quote, 
        holding=holding, 
        history=[]
    )