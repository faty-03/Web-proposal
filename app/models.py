from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    cash_balance = db.Column(db.Float, default=10000.0, nullable=False)

    holdings = db.relationship('PortfolioItem', backref='owner', lazy=True)
    transactions = db.relationship('Transaction', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # Make sure these two methods are inside the User class:
    def update_balance(self, amount: float):
        self.cash_balance += amount

    def get_portfolio_value(self, current_prices: dict) -> float:
        total = 0.0
        for item in self.holdings:
            price = current_prices.get(item.ticker_symbol, item.average_buy_price)
            total += item.calculate_current_value(price)
        return total

class PortfolioItem(db.Model):
    __tablename__ = 'portfolio_items'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ticker_symbol = db.Column(db.String(10), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    average_buy_price = db.Column(db.Float, nullable=False)

    def calculate_current_value(self, current_price: float) -> float:
        return self.quantity * current_price

    def calculate_gain_loss(self, current_price: float) -> float:
        return (current_price - self.average_buy_price) * self.quantity

class Transaction(db.Model):
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ticker_symbol = db.Column(db.String(10), nullable=False)
    transaction_type = db.Column(db.String(4), nullable=False)  # 'BUY' or 'SELL'
    shares = db.Column(db.Integer, nullable=False)
    price_per_share = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def get_total_amount(self) -> float:
        return self.shares * self.price_per_share
        