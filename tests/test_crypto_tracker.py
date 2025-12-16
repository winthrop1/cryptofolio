"""Comprehensive unit tests for crypto_tracker.py"""

import pytest
import json
from unittest.mock import Mock
import requests
from crypto_tracker import CryptoTracker


class TestCryptoTrackerInit:
    """Test suite for __init__ method"""

    def test_init_with_default_portfolio(self, tmp_path, valid_portfolio_data):
        """Test initialization with default portfolio file"""
        portfolio_path = tmp_path / "portfolio.json"
        portfolio_path.write_text(json.dumps(valid_portfolio_data))

        tracker = CryptoTracker(str(portfolio_path))

        assert tracker.portfolio_file == str(portfolio_path)
        assert tracker.portfolio_data == valid_portfolio_data
        assert tracker.coingecko_base_url == "https://api.coingecko.com/api/v3"

    def test_init_loads_portfolio_data(self, tracker_with_valid_portfolio):
        """Test that portfolio data is loaded during initialization"""
        assert len(tracker_with_valid_portfolio.portfolio_data["holdings"]) == 2

    def test_init_with_custom_path(self, tmp_path, valid_portfolio_data):
        """Test initialization with custom portfolio file path"""
        custom_path = tmp_path / "custom_portfolio.json"
        custom_path.write_text(json.dumps(valid_portfolio_data))

        tracker = CryptoTracker(str(custom_path))

        assert tracker.portfolio_file == str(custom_path)


class TestLoadPortfolio:
    """Test suite for _load_portfolio method"""

    def test_load_valid_portfolio(self, tmp_path, valid_portfolio_data):
        """Test loading a valid portfolio JSON file"""
        portfolio_path = tmp_path / "portfolio.json"
        portfolio_path.write_text(json.dumps(valid_portfolio_data))

        tracker = CryptoTracker(str(portfolio_path))

        assert tracker.portfolio_data == valid_portfolio_data
        assert len(tracker.portfolio_data["holdings"]) == 2

    def test_load_nonexistent_file(self, tmp_path, capsys):
        """Test handling of missing portfolio file"""
        portfolio_path = tmp_path / "nonexistent.json"

        tracker = CryptoTracker(str(portfolio_path))
        captured = capsys.readouterr()

        assert tracker.portfolio_data == {"holdings": []}
        # New version includes helpful tip message
        assert "Tip:" in captured.out or "not found" in captured.out

    def test_load_empty_holdings(self, tracker_with_empty_portfolio):
        """Test loading portfolio with empty holdings"""
        assert tracker_with_empty_portfolio.portfolio_data == {"holdings": []}


class TestFetchCurrentPrices:
    """Test suite for fetch_current_prices method"""

    def test_fetch_prices_success(
        self, mocker, tracker_with_valid_portfolio, mock_api_success_response
    ):
        """Test successful price fetch"""
        mock_response = Mock()
        mock_response.json.return_value = mock_api_success_response
        mock_response.raise_for_status = Mock()

        mocker.patch("requests.get", return_value=mock_response)

        prices = tracker_with_valid_portfolio.fetch_current_prices(
            ["bitcoin", "ethereum"]
        )

        assert prices == {"bitcoin": 45000, "ethereum": 2500}

    def test_fetch_empty_coin_list(self, tracker_with_valid_portfolio):
        """Test fetching prices with empty coin list"""
        prices = tracker_with_valid_portfolio.fetch_current_prices([])
        assert prices == {}

    def test_fetch_with_api_timeout(self, mocker, tracker_with_valid_portfolio):
        """Test handling of API timeout"""
        mocker.patch("requests.get", side_effect=requests.exceptions.Timeout)

        prices = tracker_with_valid_portfolio.fetch_current_prices(["bitcoin"])

        assert prices == {"bitcoin": None}
        # Logging is used now instead of print

    def test_fetch_with_http_error(self, mocker, tracker_with_valid_portfolio):
        """Test handling of HTTP error responses"""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "404"
        )

        mocker.patch("requests.get", return_value=mock_response)

        prices = tracker_with_valid_portfolio.fetch_current_prices(["bitcoin"])

        assert prices == {"bitcoin": None}

    def test_fetch_partial_success(self, mocker, tracker_with_valid_portfolio):
        """Test when API returns data for some coins but not others"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "bitcoin": {"usd": 45000}
            # ethereum missing
        }
        mock_response.raise_for_status = Mock()

        mocker.patch("requests.get", return_value=mock_response)

        prices = tracker_with_valid_portfolio.fetch_current_prices(
            ["bitcoin", "ethereum"]
        )

        assert prices == {"bitcoin": 45000, "ethereum": None}

    def test_fetch_missing_usd_key(self, mocker, tracker_with_valid_portfolio):
        """Test when API response missing 'usd' key"""
        mock_response = Mock()
        mock_response.json.return_value = {"bitcoin": {}}  # Missing 'usd' key
        mock_response.raise_for_status = Mock()

        mocker.patch("requests.get", return_value=mock_response)

        prices = tracker_with_valid_portfolio.fetch_current_prices(["bitcoin"])

        assert prices == {"bitcoin": None}

    def test_fetch_with_connection_error(self, mocker, tracker_with_valid_portfolio):
        """Test handling of network connection error"""
        mocker.patch("requests.get", side_effect=requests.exceptions.ConnectionError)

        prices = tracker_with_valid_portfolio.fetch_current_prices(["bitcoin"])

        assert prices == {"bitcoin": None}

    @pytest.mark.slow
    def test_fetch_with_timeout_param(self, mocker, tracker_with_valid_portfolio):
        """Test that timeout parameter is passed to requests.get"""
        mock_get = mocker.patch("requests.get")
        mock_get.return_value.json.return_value = {}
        mock_get.return_value.raise_for_status = Mock()

        tracker_with_valid_portfolio.fetch_current_prices(["bitcoin"])

        # Verify timeout was set
        mock_get.assert_called()
        assert mock_get.call_args[1]["timeout"] == 10


class TestCalculatePortfolioValue:
    """Test suite for calculate_portfolio_value method"""

    def test_calculate_with_valid_data(self, mocker, tracker_with_valid_portfolio):
        """Test portfolio calculation with valid data"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "bitcoin": {"usd": 45000},
            "ethereum": {"usd": 2500},
        }
        mock_response.raise_for_status = Mock()
        mocker.patch("requests.get", return_value=mock_response)

        df, totals = tracker_with_valid_portfolio.calculate_portfolio_value()

        assert not df.empty
        assert len(df) == 2
        assert "Symbol" in df.columns
        assert "Current Value" in df.columns
        assert "Profit/Loss" in df.columns
        assert "total_current" in totals

    def test_calculate_profit_loss_accuracy(self, mocker, tracker_with_valid_portfolio):
        """Test accuracy of profit/loss calculations"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "bitcoin": {
                "usd": 45000
            },  # 0.5 * 45000 = 22500, initial = 0.5 * 30000 = 15000, profit = 7500
            "ethereum": {
                "usd": 2500
            },  # 2.0 * 2500 = 5000, initial = 2.0 * 1800 = 3600, profit = 1400
        }
        mock_response.raise_for_status = Mock()
        mocker.patch("requests.get", return_value=mock_response)

        df, totals = tracker_with_valid_portfolio.calculate_portfolio_value()

        # Check BTC row (first row)
        btc_row = df[df["Symbol"] == "BTC"].iloc[0]
        assert btc_row["Current Value"] == "$22,500.00"
        assert btc_row["Profit/Loss"] == "$7,500.00"
        assert btc_row["Return %"] == "50.00%"

        # Check totals
        assert totals["total_current"] == 27500.0
        assert totals["total_initial"] == 18600.0

    def test_calculate_with_empty_portfolio(self, tracker_with_empty_portfolio, capsys):
        """Test calculation with empty portfolio"""
        df, totals = tracker_with_empty_portfolio.calculate_portfolio_value()

        assert df.empty
        assert totals == {}

    def test_calculate_with_missing_prices(self, mocker, tracker_with_valid_portfolio):
        """Test calculation when API fails to return prices"""
        mocker.patch("requests.get", side_effect=requests.exceptions.RequestException)

        df, totals = tracker_with_valid_portfolio.calculate_portfolio_value()

        assert not df.empty
        # Prices will be 0 when API fails

    def test_calculate_zero_division_protection(self, tmp_path, mocker):
        """Test division by zero protection when purchase price is 0"""
        portfolio_data = {
            "holdings": [
                {
                    "coin_id": "bitcoin",
                    "symbol": "BTC",
                    "amount": 1.0,
                    "purchase_price_usd": 0,  # Edge case: free coins
                }
            ]
        }
        portfolio_path = tmp_path / "zero_price.json"
        portfolio_path.write_text(json.dumps(portfolio_data))

        mock_response = Mock()
        mock_response.json.return_value = {"bitcoin": {"usd": 45000}}
        mock_response.raise_for_status = Mock()
        mocker.patch("requests.get", return_value=mock_response)

        tracker = CryptoTracker(str(portfolio_path))
        df, totals = tracker.calculate_portfolio_value()

        # Should not crash, should handle gracefully
        assert not df.empty
        # With zero purchase price, return % should be 0 (protected)
        btc_row = df[df["Symbol"] == "BTC"].iloc[0]
        assert btc_row["Return %"] == "0.00%"


class TestDisplayPortfolio:
    """Test suite for display_portfolio method"""

    def test_display_with_valid_data(
        self, mocker, tracker_with_valid_portfolio, capsys
    ):
        """Test portfolio display with valid data"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "bitcoin": {"usd": 45000},
            "ethereum": {"usd": 2500},
        }
        mock_response.raise_for_status = Mock()
        mocker.patch("requests.get", return_value=mock_response)

        tracker_with_valid_portfolio.display_portfolio()
        captured = capsys.readouterr()

        assert "CRYPTO PORTFOLIO TRACKER" in captured.out
        assert "TOTAL PORTFOLIO VALUE" in captured.out
        assert "BTC" in captured.out
        assert "ETH" in captured.out

    def test_display_with_empty_portfolio(self, tracker_with_empty_portfolio, capsys):
        """Test display with empty portfolio"""
        tracker_with_empty_portfolio.display_portfolio()
        captured = capsys.readouterr()

        assert "No portfolio data to display" in captured.out

    def test_display_total_calculations(
        self, mocker, tracker_with_valid_portfolio, capsys
    ):
        """Test accuracy of total calculations in display"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "bitcoin": {"usd": 45000},
            "ethereum": {"usd": 2500},
        }
        mock_response.raise_for_status = Mock()
        mocker.patch("requests.get", return_value=mock_response)

        tracker_with_valid_portfolio.display_portfolio()
        captured = capsys.readouterr()

        # Total current: (0.5 * 45000) + (2.0 * 2500) = 22500 + 5000 = 27500
        assert "$27,500.00" in captured.out
        # Total initial: (0.5 * 30000) + (2.0 * 1800) = 15000 + 3600 = 18600
        assert "$18,600.00" in captured.out


class TestCSVExport:
    """Test suite for CSV export functionality"""

    def test_export_to_csv(self, mocker, tracker_with_valid_portfolio, tmp_path):
        """Test CSV export functionality"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "bitcoin": {"usd": 45000},
            "ethereum": {"usd": 2500},
        }
        mock_response.raise_for_status = Mock()
        mocker.patch("requests.get", return_value=mock_response)

        output_file = tmp_path / "output.csv"
        tracker_with_valid_portfolio.export_to_csv(str(output_file))

        assert output_file.exists()
        content = output_file.read_text()
        assert "Symbol" in content
        assert "BTC" in content


class TestMainFunction:
    """Test suite for main() function"""

    def test_main_executes(self, mocker, tmp_path, valid_portfolio_data):
        """Test that main function executes without errors"""
        from crypto_tracker import main

        # Setup
        portfolio_path = tmp_path / "portfolio.json"
        portfolio_path.write_text(json.dumps(valid_portfolio_data))

        mock_response = Mock()
        mock_response.json.return_value = {
            "bitcoin": {"usd": 45000},
            "ethereum": {"usd": 2500},
        }
        mock_response.raise_for_status = Mock()
        mocker.patch("requests.get", return_value=mock_response)

        # Mock sys.argv to test CLI
        mocker.patch("sys.argv", ["crypto_tracker.py", "-f", str(portfolio_path)])

        # Should not raise any exceptions
        main()
