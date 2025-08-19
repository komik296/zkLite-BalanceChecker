# zkLite Balance Checker

A Python script to check token balances for multiple wallet addresses on zkSync Lite using web scraping.

## Features

-  Check token balances for multiple wallet addresses
-  Support for both regular tokens and NFTs
-  Automatic duplicate address removal
-  Detailed results with statistics
-  Export results to text file

## Requirements

- Python 3.7+
- playwright library

## Installation

1. Clone this repository:
```bash
git clone https://github.com/your-username/zkLite-BalanceChecker.git
cd zkLite-BalanceChecker
```

2. Install required dependencies:
```bash
pip install playwright
playwright install chromium
```

## Usage

1. **Add your wallet addresses** to the `address.txt` file (one address per line):
```
0x585e79995217350756f6bd2661e7262e3d90028c
0xcb4c8cea953426abef62e95d0525a8c4ef2a3a3b
0x9A73f1c2B482d67c3E9D1f5a0B44C85E6F8a12B4
```

2. **Run the script**:
```bash
python main.py
```

3. **Check results** in the `results.txt` file or view them in the console output.

## Input File Format

The script accepts addresses in the following formats in `address.txt`:
- Simple address: `0x1234...`
- With arrow notation: `wallet_name ’ 0x1234...` (the script will extract the address part)

## Output

The script generates two types of output:

### Console Output
Real-time progress and results displayed in the terminal.

### File Output (`results.txt`)
Detailed report containing:
- Address processing statistics
- Individual token balances for each address
- Final statistics with total tokens by type

### Example Output:
```
Addresses found: 3, unique: 3

--- Checking address: 0x585e79995217350756f6bd2661e7262e3d90028c ---
Token: USDC, Amount: 0.15797
Token: USDT, Amount: 0.158
Token: NFT-92734, Amount: 1 (NFT)

==================================================
FINAL STATISTICS
==================================================
Total tokens found: 6

Total tokens by type:
NFT-92079: 1 total
NFT-92734: 1 total
USDC: 0.31581 total
USDT: 0.31569 total
```

## How It Works

1. **Address Processing**: Reads addresses from `address.txt` and removes duplicates
2. **Web Scraping**: Uses Playwright to navigate to zkScan.io for each address
3. **Token Detection**: Extracts token information from the Account Balances section
4. **NFT Handling**: Automatically detects NFTs (tokens starting with "NFT-") and counts each as 1 unit
5. **Results Aggregation**: Summarizes all tokens by type and generates statistics

## Supported Token Types

- **Regular Tokens**: ERC-20 tokens with numeric amounts
- **NFTs**: Non-fungible tokens (detected by "NFT-" prefix), each counted as 1 unit
- **Other Tokens**: Any token with non-numeric amounts is treated as 1 unit

## Files

- `main.py` - Main script file
- `address.txt` - Input file with wallet addresses (create this file)
- `results.txt` - Output file with results (generated automatically)

## Error Handling

The script handles various scenarios:
- Missing `address.txt` file
- Invalid or empty addresses
- Network errors
- Empty wallets
- Page loading issues

## Limitations

- Requires internet connection
- Depends on zkScan.io website structure
- Rate limited by website response times (includes delays between requests)

## License

This project is for educational purposes. Use responsibly and respect website terms of service.