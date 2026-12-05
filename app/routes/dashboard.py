from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import PortfolioItem, Transaction
from app.services.market_api import MarketDataService

dashboard_bp = Blueprint('dashboard', __name__)
market_service = MarketDataService()

@dashboard_bp.route('/')
@login_required
def index():
    holdings = PortfolioItem.query.filter_by(user_id=current_user.id).all()
    transactions = (
        Transaction.query.filter_by(user_id=current_user.id)
        .order_by(Transaction.timestamp.desc())
        .limit(10)
        .all()
    )

    current_prices = {}
    for item in holdings:
        quote = market_service.get_quote(item.ticker_symbol)
        current_prices[item.ticker_symbol] = quote.current_price if quote else item.average_buy_price

    portfolio_value = current_user.get_portfolio_value(current_prices)
    total_account_value = current_user.cash_balance + portfolio_value

    return render_template(
        'dashboard/index.html',
        holdings=holdings,
        transactions=transactions,
        current_prices=current_prices,
        portfolio_value=portfolio_value,
        total_account_value=total_account_value
    )