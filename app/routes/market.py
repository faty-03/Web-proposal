from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import PortfolioItem
from app.services.market_api import MarketDataService
from app.services.trading_service import execute_buy, execute_sell

market_bp = Blueprint('market', __name__)
market_service = MarketDataService()

@market_bp.route('/search')
@login_required
def search():
    symbol = request.args.get('symbol', '').upper().strip()
    if not symbol:
        flash('Please enter a stock ticker symbol (e.g., AAPL, TSLA).', 'warning')
        return redirect(url_for('dashboard.index'))
    return redirect(url_for('market.stock_detail', symbol=symbol))

@market_bp.route('/stock/<symbol>')
@login_required
def stock_detail(symbol):
    symbol = symbol.upper().strip()
    stock = market_service.get_quote(symbol)
    if not stock:
        flash(f'Could not find stock ticker "{symbol}".', 'danger')
        return redirect(url_for('dashboard.index'))

    holding = PortfolioItem.query.filter_by(user_id=current_user.id, ticker_symbol=symbol).first()
    history = market_service.get_historical_prices(symbol, period="1mo")

    return render_template(
        'market/stock_detail.html',
        stock=stock,
        holding=holding,
        history=history
    )

@market_bp.route('/trade/<symbol>', methods=['POST'])
@login_required
def trade(symbol):
    symbol = symbol.upper().strip()
    action = request.form.get('action')
    try:
        shares = int(request.form.get('shares', 0))
    except ValueError:
        flash('Please enter a valid whole number of shares.', 'danger')
        return redirect(url_for('market.stock_detail', symbol=symbol))

    stock = market_service.get_quote(symbol)
    if not stock:
        flash('Unable to fetch live price to execute trade.', 'danger')
        return redirect(url_for('dashboard.index'))

    if action == 'BUY':
        success, message = execute_buy(current_user, symbol, shares, stock.current_price)
    elif action == 'SELL':
        success, message = execute_sell(current_user, symbol, shares, stock.current_price)
    else:
        success, message = False, 'Invalid trade action.'

    flash(message, 'success' if success else 'danger')
    return redirect(url_for('market.stock_detail', symbol=symbol))