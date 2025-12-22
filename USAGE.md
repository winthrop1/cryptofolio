# Usage Guide

Complete guide for using the Personal Crypto Tracking Tool.

## Table of Contents
- [Installation](#installation)
- [Command-Line Interface](#command-line-interface)
- [Configuring Your Portfolio](#configuring-your-portfolio)
- [Running the Tracker](#running-the-tracker)
- [CSV Export](#csv-export)
- [Environment Variables](#environment-variables)
- [Troubleshooting](#troubleshooting)

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or download the project**:
   ```bash
   cd /path/to/crypto-tracker
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   Or install individually:
   ```bash
   pip install requests pandas
   ```

3. **Verify installation**:
   ```bash
   python crypto_tracker.py --help
   ```

## Command-Line Interface

The tracker provides a professional CLI with multiple options:

### Basic Syntax

```bash
python crypto_tracker.py [OPTIONS]
```

### Available Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--file FILE` | `-f` | Path to portfolio JSON file | `portfolio.json` or `$PORTFOLIO_FILE` |
| `--verbose` | `-v` | Enable verbose logging (DEBUG level) | INFO level |
| `--csv OUTPUT` | | Export portfolio to CSV file | No export |
| `--version` | | Show version and exit | - |
| `--help` | `-h` | Show help message and exit | - |

### Usage Examples

```bash
# Basic usage (uses portfolio.json by default)
python crypto_tracker.py

# Use custom portfolio file
python crypto_tracker.py -f my_portfolio.json
python crypto_tracker.py --file /path/to/portfolio.json

# Enable verbose logging to see API calls and debug info
python crypto_tracker.py -v

# Export to CSV
python crypto_tracker.py --csv output.csv

# Combine options
python crypto_tracker.py -f custom.json -v --csv report.csv

# Show version
python crypto_tracker.py --version

# Show help
python crypto_tracker.py --help
```

### Output Verbosity

**Normal mode** (default):
- Shows portfolio table and totals
- Warnings for missing prices
- Error messages only

**Verbose mode** (`-v`):
- All normal output
- Debug logging messages
- API request details
- Retry attempts
- Detailed error traces

Example:
```bash
# Normal output - clean and simple
python crypto_tracker.py

# Verbose output - includes debug info
python crypto_tracker.py -v
```

## Configuring Your Portfolio

Edit the `portfolio.json` file to add your cryptocurrency holdings.

### Portfolio Format

```json
{
  "holdings": [
    {
      "coin_id": "bitcoin",
      "symbol": "BTC",
      "amount": 0.5,
      "purchase_price_usd": 30000
    }
  ]
}
```

### Field Descriptions

- **coin_id**: CoinGecko coin identifier (see below for how to find)
- **symbol**: Ticker symbol (e.g., BTC, ETH)
- **amount**: Quantity of coins you own
- **purchase_price_usd**: Price per coin when you bought it (in USD)

### Finding CoinGecko Coin IDs

To find the correct `coin_id` for a cryptocurrency:

1. Visit: https://www.coingecko.com/
2. Search for your coin
3. Check the URL - the coin ID is in the path

   Example: `https://www.coingecko.com/en/coins/bitcoin` → coin_id = `bitcoin`

**Common Coin IDs**:
- Bitcoin: `bitcoin`
- Ethereum: `ethereum`
- Cardano: `cardano`
- Solana: `solana`
- Polkadot: `polkadot`
- Ripple: `ripple`
- Dogecoin: `dogecoin`
- Chainlink: `chainlink`
- Polygon: `matic-network`
- Avalanche: `avalanche-2`

### Adding Multiple Holdings

Simply add more objects to the `holdings` array:

```json
{
  "holdings": [
    {
      "coin_id": "bitcoin",
      "symbol": "BTC",
      "amount": 0.5,
      "purchase_price_usd": 30000
    },
    {
      "coin_id": "ethereum",
      "symbol": "ETH",
      "amount": 2.0,
      "purchase_price_usd": 1800
    },
    {
      "coin_id": "cardano",
      "symbol": "ADA",
      "amount": 1000,
      "purchase_price_usd": 0.50
    }
  ]
}
```

## Running the Tracker

### Basic Usage

Run the script from the command line:

```bash
python crypto_tracker.py
```

This will:
1. Load your portfolio from `portfolio.json`
2. Fetch current prices from CoinGecko
3. Calculate profit/loss for each holding
4. Display formatted results

### Understanding the Output

```
Symbol  Amount  Purchase Price  Current Price  Initial Value  Current Value  Profit/Loss  Return %
BTC     0.5     $30,000.00     $45,000.00     $15,000.00    $22,500.00     $7,500.00    50.00%
```

- **Symbol**: Cryptocurrency ticker
- **Amount**: Quantity you own
- **Purchase Price**: Price when you bought
- **Current Price**: Live price from CoinGecko
- **Initial Value**: What you paid (Amount × Purchase Price)
- **Current Value**: What it's worth now (Amount × Current Price)
- **Profit/Loss**: Gain or loss in USD (Current - Initial)
- **Return %**: Percentage return on investment

### Summary Statistics

At the bottom, you'll see totals:

```
TOTAL PORTFOLIO VALUE:    $28,150.00  (current worth)
TOTAL INITIAL INVESTMENT: $19,100.00  (what you paid)
TOTAL PROFIT/LOSS:        $9,050.00   (gain/loss)
TOTAL RETURN:             47.38%      (ROI percentage)
```

## CSV Export

Export your portfolio data to CSV format for further analysis in Excel, Google Sheets, or other tools.

### Basic CSV Export

```bash
python crypto_tracker.py --csv output.csv
```

This will:
1. Display your portfolio as usual
2. Save the data to `output.csv`
3. Include all columns: Symbol, Amount, Purchase Price, Current Price, etc.

### CSV Export with Custom Portfolio

```bash
python crypto_tracker.py -f custom_portfolio.json --csv report.csv
```

### CSV File Format

The exported CSV includes all portfolio columns:
```csv
Symbol,Amount,Purchase Price,Current Price,Initial Value,Current Value,Profit/Loss,Return %
BTC,0.5,"$30,000.00","$45,000.00","$15,000.00","$22,500.00","$7,500.00",50.00%
ETH,2.0,"$1,800.00","$2,500.00","$3,600.00","$5,000.00","$1,400.00",38.89%
```

**Note**: Values include formatting ($ signs, commas, %) for readability.

### Use Cases for CSV Export

- **Spreadsheet Analysis**: Import into Excel/Google Sheets for custom calculations
- **Record Keeping**: Save periodic snapshots of your portfolio
- **Tax Preparation**: Maintain records for capital gains/losses
- **Sharing**: Share portfolio performance reports

## Environment Variables

Configure the tracker using environment variables for flexibility and security.

### Available Environment Variables

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `PORTFOLIO_FILE` | Default portfolio file path | `portfolio.json` | `~/crypto/holdings.json` |
| `COINGECKO_BASE_URL` | CoinGecko API base URL | `https://api.coingecko.com/api/v3` | Custom API endpoint |

### Advanced Configuration

The tracker includes built-in timeout and retry settings that can be modified in the code:

**Default Configuration** (in `crypto_tracker.py`):
```python
DEFAULT_CONFIG = {
    "api_url": "https://api.coingecko.com/api/v3",
    "timeout": 10,        # API request timeout in seconds
    "max_retries": 3,     # Maximum retry attempts for failed requests
}
```

**Retry Behavior:**
- **Timeout errors**: Retries with exponential backoff (1s, 2s, 4s)
- **Rate limit (429)**: Waits 60 seconds before retry
- **Server errors (5xx)**: Retries with exponential backoff
- **Client errors (4xx)**: Fails immediately without retry
- **Connection errors**: Fails immediately without retry

To customize these values, modify the `DEFAULT_CONFIG` dictionary in `crypto_tracker.py`.

### Using Environment Variables

**macOS/Linux:**
```bash
# Set for current session
export PORTFOLIO_FILE="~/Documents/crypto_holdings.json"
export COINGECKO_BASE_URL="https://api.coingecko.com/api/v3"

# Run tracker (uses environment variables)
python crypto_tracker.py

# Set for single command
PORTFOLIO_FILE="custom.json" python crypto_tracker.py
```

**Windows (PowerShell):**
```powershell
$env:PORTFOLIO_FILE="C:\Users\YourName\crypto_holdings.json"
python crypto_tracker.py
```

**Windows (Command Prompt):**
```cmd
set PORTFOLIO_FILE=C:\Users\YourName\crypto_holdings.json
python crypto_tracker.py
```

### Priority Order

The tracker looks for portfolio file in this order:
1. Command-line argument (`-f` / `--file`)
2. Environment variable (`$PORTFOLIO_FILE`)
3. Default (`portfolio.json` in current directory)

Example:
```bash
# Uses environment variable
export PORTFOLIO_FILE="holdings.json"
python crypto_tracker.py

# CLI argument overrides environment variable
python crypto_tracker.py -f override.json
```

### Configuration File Example

For permanent configuration, add to your shell profile:

**bash (~/.bashrc or ~/.bash_profile):**
```bash
export PORTFOLIO_FILE="$HOME/.crypto/portfolio.json"
```

**zsh (~/.zshrc):**
```bash
export PORTFOLIO_FILE="$HOME/.crypto/portfolio.json"
```

Then reload: `source ~/.bashrc` or restart terminal.

## Troubleshooting

### Error: portfolio.json not found

Make sure `portfolio.json` exists in the same directory as `crypto_tracker.py`.

### Error: Could not fetch price for [SYMBOL]

- Check internet connection
- Verify the `coin_id` is correct in portfolio.json
- CoinGecko API might be rate-limited (wait a minute and try again)

### Invalid JSON format

Ensure `portfolio.json` has valid JSON syntax:
- Use double quotes, not single quotes
- No trailing commas
- Proper brackets and braces

Use a JSON validator if needed: https://jsonlint.com/

## Advanced Usage

### Making the Script Executable (Unix/Mac)

```bash
chmod +x crypto_tracker.py
./crypto_tracker.py
```

### Scheduling Regular Updates (Mac/Linux)

Add to crontab to run every hour:

```bash
crontab -e
```

Add line:
```
0 * * * * cd /path/to/crypto-tracker && python crypto_tracker.py >> tracker.log
```

### Saving Output to File

```bash
python crypto_tracker.py > output.txt
```

## Tips

1. **Update regularly**: Cryptocurrency prices are volatile - check frequently
2. **Backup portfolio.json**: Keep a copy of your portfolio configuration
3. **Use accurate purchase prices**: Better data = better insights
4. **Consider multiple purchases**: For coins bought at different prices, calculate average cost
5. **API limits**: Don't run the script too frequently (respect CoinGecko rate limits)

## Next Steps

Once comfortable with the basics, consider:
- Adding more cryptocurrencies to your portfolio
- Tracking different purchase dates
- Exporting data to CSV
- Building a web interface
- Adding price alerts

## Support

For issues with:
- **CoinGecko API**: Check https://www.coingecko.com/en/api
- **Python/Pandas**: Consult official documentation
- **This tool**: Review code in `crypto_tracker.py`
