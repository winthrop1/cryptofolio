"""Shared fixtures for crypto tracker tests"""

import pytest
import json
from pathlib import Path
from crypto_tracker import CryptoTracker


@pytest.fixture
def valid_portfolio_data():
    """Sample valid portfolio data"""
    return {
        "holdings": [
            {
                "coin_id": "bitcoin",
                "symbol": "BTC",
                "amount": 0.5,
                "purchase_price_usd": 30000,
            },
            {
                "coin_id": "ethereum",
                "symbol": "ETH",
                "amount": 2.0,
                "purchase_price_usd": 1800,
            },
        ]
    }


@pytest.fixture
def empty_portfolio_data():
    """Empty portfolio"""
    return {"holdings": []}


@pytest.fixture
def single_coin_portfolio_data():
    """Portfolio with single coin"""
    return {
        "holdings": [
            {
                "coin_id": "cardano",
                "symbol": "ADA",
                "amount": 1000,
                "purchase_price_usd": 0.50,
            }
        ]
    }


@pytest.fixture
def mock_api_success_response():
    """Successful API response data"""
    return {"bitcoin": {"usd": 45000}, "ethereum": {"usd": 2500}}


@pytest.fixture
def mock_api_single_coin_response():
    """API response for single coin"""
    return {"cardano": {"usd": 0.65}}


@pytest.fixture
def portfolio_file_path(tmp_path):
    """Create temporary portfolio file path"""
    portfolio_path = tmp_path / "test_portfolio.json"
    return portfolio_path


@pytest.fixture
def tracker_with_valid_portfolio(tmp_path, valid_portfolio_data):
    """CryptoTracker instance with valid test data"""
    portfolio_path = tmp_path / "portfolio.json"
    portfolio_path.write_text(json.dumps(valid_portfolio_data))
    return CryptoTracker(str(portfolio_path))


@pytest.fixture
def tracker_with_empty_portfolio(tmp_path, empty_portfolio_data):
    """CryptoTracker instance with empty portfolio"""
    portfolio_path = tmp_path / "portfolio.json"
    portfolio_path.write_text(json.dumps(empty_portfolio_data))
    return CryptoTracker(str(portfolio_path))


@pytest.fixture
def tracker_with_single_coin(tmp_path, single_coin_portfolio_data):
    """CryptoTracker instance with single coin"""
    portfolio_path = tmp_path / "portfolio.json"
    portfolio_path.write_text(json.dumps(single_coin_portfolio_data))
    return CryptoTracker(str(portfolio_path))
