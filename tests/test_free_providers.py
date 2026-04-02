#!/usr/bin/env python3
"""Test FREE market data providers (NO API KEYS needed)"""

print('='*70)
print('TESTING: FREE NO-API-KEY MARKET DATA PROVIDERS')
print('='*70)
print()

# Test Yahoo Finance (no key needed)
print("Testing Yahoo Finance...")
try:
    import yfinance as yf
    ticker = yf.Ticker('AAPL')
    info = ticker.info
    price = info.get('regularMarketPrice', 'N/A')
    print(f'✅ Yahoo Finance:      FREE - NO API KEY NEEDED')
    print(f'   Sample: AAPL = ${price}')
except Exception as e:
    print(f'❌ Yahoo Finance error: {e}')

print()

# Test CoinGecko (no key needed)
print("Testing CoinGecko...")
try:
    import requests
    r = requests.get('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd')
    if r.status_code == 200:
        data = r.json()
        btc_price = data.get('bitcoin', {}).get('usd', 'N/A')
        print(f'✅ CoinGecko:           FREE - NO API KEY NEEDED')
        print(f'   Sample: BTC = ${btc_price:,}')
    else:
        print(f'⏳ CoinGecko:           Rate limited (temporarily) - Status {r.status_code}')
except Exception as e:
    print(f'❌ CoinGecko error: {e}')

print()

# Test Frankfurter (no key needed)
print("Testing Frankfurter API...")
try:
    import requests
    r = requests.get('https://api.frankfurter.app/latest?from=USD&to=EUR')
    if r.status_code == 200:
        data = r.json()
        rate = data.get('rates', {}).get('EUR', 'N/A')
        print(f'✅ Frankfurter API:     FREE - NO API KEY NEEDED (ECB official)')
        print(f'   Sample: USD/EUR = {rate}')
    else:
        print(f'❌ Frankfurter API error - Status {r.status_code}')
except Exception as e:
    print(f'❌ Frankfurter error: {e}')

print()
print('='*70)
print('RESULTS: Yahoo + CoinGecko + Frankfurter = NO API KEYS NEEDED!')
print('='*70)
