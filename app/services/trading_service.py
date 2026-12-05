from app import db
from app.models import User, PortfolioItem, Transaction

def execute_buy(user: User, symbol: str, shares: int, price_per_share: float) -> tuple[bool, str]:
    if shares <= 0:
        return False, "Shares must be greater than zero."

    total_cost = shares * price_per_share
    if user.cash_balance < total_cost:
        return False, "Insufficient virtual cash balance."

    user.update_balance(-total_cost)

    holding = PortfolioItem.query.filter_by(user_id=user.id, ticker_symbol=symbol).first()
    if holding:
        total_shares = holding.quantity + shares
        total_value = (holding.quantity * holding.average_buy_price) + total_cost
        holding.average_buy_price = round(total_value / total_shares, 2)
        holding.quantity = total_shares
    else:
        holding = PortfolioItem(
            user_id=user.id,
            ticker_symbol=symbol,
            quantity=shares,
            average_buy_price=price_per_share
        )
        db.session.add(holding)

    tx = Transaction(
        user_id=user.id,
        ticker_symbol=symbol,
        transaction_type="BUY",
        shares=shares,
        price_per_share=price_per_share
    )
    db.session.add(tx)
    db.session.commit()
    return True, f"Bought {shares} shares of {symbol} at ${price_per_share:.2f}."

def execute_sell(user: User, symbol: str, shares: int, price_per_share: float) -> tuple[bool, str]:
    if shares <= 0:
        return False, "Shares must be greater than zero."

    holding = PortfolioItem.query.filter_by(user_id=user.id, ticker_symbol=symbol).first()
    if not holding or holding.quantity < shares:
        return False, "Not enough shares to sell."

    total_proceeds = shares * price_per_share
    user.update_balance(total_proceeds)

    holding.quantity -= shares
    if holding.quantity == 0:
        db.session.delete(holding)

    tx = Transaction(
        user_id=user.id,
        ticker_symbol=symbol,
        transaction_type="SELL",
        shares=shares,
        price_per_share=price_per_share
    )
    db.session.add(tx)
    db.session.commit()
    return True, f"Sold {shares} shares of {symbol} at ${price_per_share:.2f}."