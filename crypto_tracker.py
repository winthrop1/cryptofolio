#!/usr/bin/env python3
"""
Personal Crypto Tracking Tool
Fetches live cryptocurrency prices and calculates portfolio returns
"""

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import pandas as pd
import requests

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib


# Default configuration
DEFAULT_CONFIG = {
    "api_url": "https://api.coingecko.com/api/v3",
    "timeout": 10,
    "max_retries": 3,
}


def get_version() -> str:
    """Read version from pyproject.toml"""
    try:
        # Try to find pyproject.toml relative to this script
        script_dir = Path(__file__).parent
        pyproject_path = script_dir / "pyproject.toml"

        if pyproject_path.exists():
            with open(pyproject_path, "rb") as f:
                data = tomllib.load(f)
                return data.get("project", {}).get("version", "1.0.1")
    except Exception:
        pass

    # Fallback version if can't read from pyproject.toml
    return "1.0.1"


def setup_logging(verbose: bool = False) -> None:
    """Configure logging with appropriate level and format."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()],
    )


class CryptoTracker:
    """Main class for tracking cryptocurrency portfolio"""

    def __init__(
        self,
        portfolio_file: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        self.logger = logging.getLogger(__name__)
        self.config = config or DEFAULT_CONFIG.copy()

        # Get portfolio file from parameter, environment variable, or default
        self.portfolio_file = portfolio_file or os.getenv(
            "PORTFOLIO_FILE", "portfolio.json"
        )

        self.portfolio_data = self._load_portfolio()

        # Get API URL from environment or config
        self.coingecko_base_url = os.getenv(
            "COINGECKO_BASE_URL", self.config["api_url"]
        )

    def _validate_portfolio(self, data: Dict) -> List[str]:
        """
        Validate portfolio data structure and values.
        Returns list of validation errors (empty if valid).
        """
        errors = []

        if "holdings" not in data:
            errors.append("Missing 'holdings' key in portfolio")
            return errors

        if not isinstance(data["holdings"], list):
            errors.append("'holdings' must be a list")
            return errors

        for idx, holding in enumerate(data["holdings"]):
            # Check required fields
            required = ["coin_id", "symbol", "amount", "purchase_price_usd"]
            for field in required:
                if field not in holding:
                    errors.append(f"Holding {idx}: missing '{field}'")

            # Validate string fields
            if "coin_id" in holding:
                if not isinstance(holding["coin_id"], str):
                    errors.append(f"Holding {idx}: coin_id must be a string")
                elif not holding["coin_id"].strip():
                    errors.append(f"Holding {idx}: coin_id cannot be empty")

            if "symbol" in holding:
                if not isinstance(holding["symbol"], str):
                    errors.append(f"Holding {idx}: symbol must be a string")
                elif not holding["symbol"].strip():
                    errors.append(f"Holding {idx}: symbol cannot be empty")

            # Validate numeric fields
            if "amount" in holding:
                if not isinstance(holding["amount"], (int, float)):
                    errors.append(f"Holding {idx}: amount must be numeric")
                elif holding["amount"] <= 0:
                    errors.append(f"Holding {idx}: amount must be positive")

            if "purchase_price_usd" in holding:
                if not isinstance(holding["purchase_price_usd"], (int, float)):
                    errors.append(f"Holding {idx}: purchase_price_usd must be numeric")
                elif holding["purchase_price_usd"] < 0:
                    errors.append(
                        f"Holding {idx}: purchase_price_usd cannot be negative"
                    )

        return errors

    def _load_portfolio(self) -> Dict:
        """Load and validate portfolio data from JSON file"""
        try:
            with open(self.portfolio_file, "r") as f:
                data = json.load(f)

            # Validate portfolio data
            errors = self._validate_portfolio(data)
            if errors:
                self.logger.error("Portfolio validation failed:")
                for error in errors:
                    self.logger.error(f"  - {error}")
                sys.exit(1)

            return data

        except FileNotFoundError:
            self.logger.error(f"Portfolio file not found: {self.portfolio_file}")
            print(f"\nError: {self.portfolio_file} not found")
            print(f"Tip: Copy portfolio.example.json to {self.portfolio_file}")
            print("Then edit it with your cryptocurrency holdings.\n")
            sys.exit(1)

        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in {self.portfolio_file}: {e}")
            sys.exit(1)

    def _fetch_with_retry(
        self, url: str, params: Dict, max_retries: Optional[int] = None
    ) -> Optional[requests.Response]:
        """
        Fetch data with exponential backoff retry logic.
        Retries only on transient errors (timeouts, 5xx, 429).
        """
        if max_retries is None:
            max_retries = self.config.get("max_retries", 3)

        for attempt in range(max_retries):
            try:
                timeout = self.config.get("timeout", 10)
                response = requests.get(url, params=params, timeout=timeout)
                response.raise_for_status()
                return response

            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    wait_time = 2**attempt  # 1s, 2s, 4s
                    self.logger.warning(f"Timeout, retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    self.logger.error("Max retries reached due to timeout")
                    return None

            except requests.exceptions.HTTPError as e:
                if hasattr(e, "response") and e.response is not None:
                    if e.response.status_code == 429:  # Rate limit
                        self.logger.warning("Rate limited by API, waiting 60s...")
                        time.sleep(60)
                        continue
                    elif e.response.status_code >= 500:  # Server error
                        if attempt < max_retries - 1:
                            wait_time = 2**attempt
                            self.logger.warning(
                                f"Server error, retrying in {wait_time}s..."
                            )
                            time.sleep(wait_time)
                        else:
                            self.logger.error(f"Server error: {e}")
                            return None
                    else:
                        self.logger.error(f"HTTP error: {e}")
                        return None
                else:
                    self.logger.error(f"HTTP error: {e}")
                    return None

            except requests.exceptions.ConnectionError:
                self.logger.error("Network connection error")
                return None

            except requests.exceptions.RequestException as e:
                self.logger.error(f"Request error: {e}")
                return None

        return None

    def fetch_current_prices(self, coin_ids: List[str]) -> Dict[str, Optional[float]]:
        """
        Fetch current prices for given coin IDs from CoinGecko API

        Args:
            coin_ids: List of CoinGecko coin IDs (e.g., ['bitcoin', 'ethereum'])

        Returns:
            Dictionary mapping coin_id to current price in USD (None if unavailable)
        """
        if not coin_ids:
            return {}

        # Join coin IDs for API request
        ids_param = ",".join(coin_ids)
        url = f"{self.coingecko_base_url}/simple/price"
        params = {"ids": ids_param, "vs_currencies": "usd"}

        response = self._fetch_with_retry(url, params)

        if response is None:
            self.logger.error("Failed to fetch prices from API")
            return {coin_id: None for coin_id in coin_ids}

        try:
            data = response.json()

            # Extract prices from response
            prices = {}
            for coin_id in coin_ids:
                if coin_id in data and "usd" in data[coin_id]:
                    prices[coin_id] = data[coin_id]["usd"]
                else:
                    prices[coin_id] = None

            return prices

        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse API response: {e}")
            return {coin_id: None for coin_id in coin_ids}

    def calculate_portfolio_value(
        self,
    ) -> Tuple[pd.DataFrame, Dict[str, float]]:
        """
        Calculate portfolio value and returns

        Returns:
            Tuple of (DataFrame with portfolio analysis, totals dictionary)
        """
        holdings = self.portfolio_data.get("holdings", [])

        if not holdings:
            self.logger.warning("No holdings found in portfolio!")
            return pd.DataFrame(), {}

        # Get all coin IDs
        coin_ids = [holding["coin_id"] for holding in holdings]

        # Fetch current prices
        current_prices = self.fetch_current_prices(coin_ids)

        # Calculate metrics for each holding
        portfolio_rows = []
        total_initial = 0
        total_current = 0

        for holding in holdings:
            coin_id = holding["coin_id"]
            symbol = holding["symbol"]
            amount = holding["amount"]
            purchase_price = holding["purchase_price_usd"]

            current_price = current_prices.get(coin_id)

            # Calculate values
            initial_value = amount * purchase_price

            if current_price is None:
                self.logger.warning(f"Could not fetch price for {symbol}")
                # Display N/A for unavailable prices
                current_price_display = "N/A"
                current_value_display = "N/A"
                profit_loss_display = "N/A"
                profit_loss_pct_display = "N/A"
                # Don't add to totals if price unavailable
            else:
                current_value = amount * current_price
                profit_loss = current_value - initial_value

                if initial_value > 0:
                    profit_loss_pct = (profit_loss / initial_value * 100)
                    profit_loss_pct_display = f"{profit_loss_pct:,.2f}%"
                else:
                    profit_loss_pct_display = "N/A"

                current_price_display = f"${current_price:,.2f}"
                current_value_display = f"${current_value:,.2f}"
                profit_loss_display = f"${profit_loss:,.2f}"

                total_initial += initial_value
                total_current += current_value

            portfolio_rows.append(
                {
                    "Symbol": symbol,
                    "Amount": amount,
                    "Purchase Price": f"${purchase_price:,.2f}",
                    "Current Price": current_price_display,
                    "Initial Value": f"${initial_value:,.2f}",
                    "Current Value": current_value_display,
                    "Profit/Loss": profit_loss_display,
                    "Return %": profit_loss_pct_display,
                }
            )

        total_profit_loss = total_current - total_initial
        total_return_pct = (
            (total_profit_loss / total_initial * 100) if total_initial > 0 else 0
        )

        totals = {
            "total_initial": total_initial,
            "total_current": total_current,
            "total_profit_loss": total_profit_loss,
            "total_return_pct": total_return_pct,
        }

        return pd.DataFrame(portfolio_rows), totals

    def display_portfolio(self):
        """Display portfolio summary with formatted output"""
        print("\n" + "=" * 80)
        print("CRYPTO PORTFOLIO TRACKER")
        print("=" * 80 + "\n")

        df, totals = self.calculate_portfolio_value()

        if df.empty:
            print("No portfolio data to display.")
            return

        print(df.to_string(index=False))

        if totals:
            print("\n" + "-" * 80)
            print(f"TOTAL PORTFOLIO VALUE:    ${totals['total_current']:,.2f}")
            print(f"TOTAL INITIAL INVESTMENT: ${totals['total_initial']:,.2f}")
            print(f"TOTAL PROFIT/LOSS:        ${totals['total_profit_loss']:,.2f}")
            print(f"TOTAL RETURN:             {totals['total_return_pct']:,.2f}%")
            print("=" * 80 + "\n")

    def export_to_csv(self, output_file: str) -> None:
        """Export portfolio data to CSV file with clean numeric values."""
        holdings = self.portfolio_data.get("holdings", [])

        if not holdings:
            self.logger.warning("No data to export")
            print("No data to export.")
            return

        # Get all coin IDs
        coin_ids = [holding["coin_id"] for holding in holdings]

        # Fetch current prices
        current_prices = self.fetch_current_prices(coin_ids)

        # Calculate metrics for each holding with clean numeric values
        portfolio_rows = []

        for holding in holdings:
            coin_id = holding["coin_id"]
            symbol = holding["symbol"]
            amount = holding["amount"]
            purchase_price = holding["purchase_price_usd"]

            current_price = current_prices.get(coin_id)

            if current_price is None:
                # Use None for unavailable prices in CSV
                current_value = None
                profit_loss = None
                profit_loss_pct = None
            else:
                # Calculate values
                initial_value = amount * purchase_price
                current_value = amount * current_price
                profit_loss = current_value - initial_value
                profit_loss_pct = (
                    (profit_loss / initial_value * 100) if initial_value > 0 else None
                )

            portfolio_rows.append(
                {
                    "Symbol": symbol,
                    "Amount": amount,
                    "Purchase Price": purchase_price,
                    "Current Price": current_price,
                    "Initial Value": amount * purchase_price,
                    "Current Value": current_value,
                    "Profit/Loss": profit_loss,
                    "Return %": profit_loss_pct,
                }
            )

        df_export = pd.DataFrame(portfolio_rows)
        df_export.to_csv(output_file, index=False)
        print(f"\nPortfolio exported to {output_file}")
        self.logger.info(f"Portfolio exported to {output_file}")


def main():
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description="Personal Crypto Portfolio Tracker",
        epilog="Example: python crypto_tracker.py -f my_portfolio.json -v",
    )

    parser.add_argument(
        "-f",
        "--file",
        default=None,
        help=(
            "Path to portfolio JSON file "
            "(default: portfolio.json or PORTFOLIO_FILE env var)"
        ),
    )

    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Enable verbose logging"
    )

    parser.add_argument("--csv", metavar="OUTPUT", help="Export portfolio to CSV file")

    parser.add_argument("--version", action="version", version=f"%(prog)s {get_version()}")

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.verbose)

    # Create tracker
    tracker = CryptoTracker(portfolio_file=args.file)

    # Display portfolio
    tracker.display_portfolio()

    # Export if requested
    if args.csv:
        tracker.export_to_csv(args.csv)


if __name__ == "__main__":
    main()
