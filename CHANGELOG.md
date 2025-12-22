# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2025-12-17

### Fixed
- **CSV Export Bug**: CSV export now outputs clean numeric values instead of formatted strings (e.g., `45000.00` instead of `"$45,000.00"`), making data usable for spreadsheet calculations
- **Missing Portfolio File**: Program now exits with error code 1 when portfolio file is not found, instead of silently continuing with empty data
- **Failed API Prices**: Coins with unavailable prices now display "N/A" instead of misleading "$0.00" values
- **Division by Zero**: Return percentage now shows "N/A" instead of "0%" when purchase price is zero
- **Input Validation**: Added comprehensive validation for `coin_id` and `symbol` fields (must be non-empty strings)

### Changed
- Improved error messages and user feedback throughout
- CSV export no longer adds unavailable prices to portfolio totals
- Enhanced type checking in portfolio validation

## [1.0.0] - 2025-12-17

### Added
- Initial release of CryptoFolio portfolio tracker
- Live cryptocurrency price fetching via CoinGecko API
- Portfolio value and ROI calculations
- Professional CLI interface with argparse
- CSV export functionality
- JSON-based portfolio storage
- Comprehensive input validation
- Exponential backoff retry logic for API failures
- Rate limit handling (429 errors)
- Configurable timeout and retry settings
- Environment variable support (`PORTFOLIO_FILE`, `COINGECKO_BASE_URL`)
- Verbose logging mode
- Type hints throughout codebase
- Comprehensive documentation (README, USAGE, CONTRIBUTING)
- MIT License

### Technical Details
- Python 3.8+ support
- Dependencies: `requests`, `pandas`
- Modern Python packaging with `pyproject.toml`
- Security-conscious `.gitignore` to protect sensitive portfolio data
