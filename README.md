# CryptoFolio - Personal Crypto Portfolio Tracker

![Python 3.8+](https://img.shields.io/badge/python-3.8%20|%203.9%20|%203.10%20|%203.11%20|%203.12-blue)
![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Tests](https://img.shields.io/badge/tests-24%20passed-success)
![Coverage](https://img.shields.io/badge/coverage-81%25-brightgreen)

A Python-based cryptocurrency portfolio tracker that fetches live token prices via CoinGecko API and calculates portfolio returns.

## Overview

This tool helps you track your cryptocurrency investments by:
- Fetching real-time prices from CoinGecko API
- Calculating current portfolio value
- Computing profit/loss for each holding
- Displaying overall portfolio performance

## Features

### Core Features
- **Live Price Tracking**: Real-time cryptocurrency prices via CoinGecko API
- **Portfolio Analysis**: Calculate returns, profit/loss, and ROI
- **Multi-Asset Support**: Track multiple cryptocurrencies in one portfolio
- **CLI Interface**: Professional command-line interface with argparse
- **CSV Export**: Export portfolio data to CSV for further analysis
- **JSON-Based Storage**: Easy to edit portfolio holdings

### Developer Features
- **Comprehensive Testing**: 24 tests with 81%+ coverage
- **Input Validation**: Validates portfolio data structure and values
- **Retry Logic**: Exponential backoff for transient API failures
- **Logging System**: Proper logging with configurable verbosity
- **Type Hints**: Full type annotations throughout
- **CI/CD Pipeline**: Automated testing on multiple Python versions
- **Code Quality**: Black formatting, Flake8 linting, mypy type checking

## Tech Stack

- **Language**: Python 3.8+
- **API**: CoinGecko API (free tier)
- **Libraries**:
  - `requests` - HTTP requests to CoinGecko API
  - `pandas` - Data manipulation and display

## Project Structure

```
crypto-tracker/
├── crypto_tracker.py    # Main script
├── portfolio.json       # Portfolio data (editable)
├── requirements.txt     # Python dependencies
├── README.md           # Project overview
└── USAGE.md            # Usage instructions
```

## Quick Start

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/cryptofolio.git
   cd cryptofolio
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Create your portfolio**:
   ```bash
   cp portfolio.example.json portfolio.json
   # Edit portfolio.json with your holdings
   ```

4. **Run the tracker**:
   ```bash
   # Basic usage
   python crypto_tracker.py

   # With custom portfolio file
   python crypto_tracker.py -f my_portfolio.json

   # With verbose logging
   python crypto_tracker.py -v

   # Export to CSV
   python crypto_tracker.py --csv output.csv

   # Show help
   python crypto_tracker.py --help
   ```

## Sample Output

```
================================================================================
CRYPTO PORTFOLIO TRACKER
================================================================================

Symbol  Amount  Purchase Price  Current Price  Initial Value  Current Value  Profit/Loss  Return %
BTC     0.5     $30,000.00     $45,000.00     $15,000.00    $22,500.00     $7,500.00    50.00%
ETH     2.0     $1,800.00      $2,500.00      $3,600.00     $5,000.00      $1,400.00    38.89%
ADA     1000    $0.50          $0.65          $500.00       $650.00        $150.00      30.00%

--------------------------------------------------------------------------------
TOTAL PORTFOLIO VALUE:    $28,150.00
TOTAL INITIAL INVESTMENT: $19,100.00
TOTAL PROFIT/LOSS:        $9,050.00
TOTAL RETURN:             47.38%
================================================================================
```

## API Information

This tool uses the **CoinGecko API** (free tier):
- No API key required
- Rate limit: ~50 calls/minute
- Provides real-time cryptocurrency prices

## Learning Objectives

This project demonstrates:
- API integration and HTTP requests
- JSON data handling
- Financial calculations (ROI, P&L)
- Data presentation with pandas
- Clean code structure and documentation

## Development

### Setup Development Environment

1. **Install development dependencies**:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. **Install pre-commit hooks**:
   ```bash
   pre-commit install
   ```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=crypto_tracker --cov-report=html

# Run specific test file
pytest tests/test_crypto_tracker.py

# Run with verbose output
pytest -v
```

### Code Quality

```bash
# Format code with Black
black .

# Lint with Flake8
flake8 .

# Type checking with mypy
mypy crypto_tracker.py

# Run all pre-commit hooks
pre-commit run --all-files
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## Future Improvements

Potential enhancements:
- Historical price tracking and charts
- Price alerts and notifications
- Multiple portfolio support
- Transaction history tracking
- Web dashboard interface
- Database integration (PostgreSQL/MongoDB)
- Tax reporting and cost basis tracking
- Support for more exchanges beyond CoinGecko

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- [CoinGecko API](https://www.coingecko.com/en/api) for cryptocurrency price data
- Built as a portfolio project to demonstrate Python development best practices

---

**Note**: This is a portfolio/educational project. Always verify cryptocurrency prices from multiple sources before making financial decisions.
