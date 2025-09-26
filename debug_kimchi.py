#!/usr/bin/env python3
"""
김치 프리미엄 함수 디버깅 스크립트
"""

import requests
import time
from datetime import datetime

# CoinGecko 심볼 매핑 테이블
COINGECKO_SYMBOL_MAPPING = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "XRP": "ripple",
    "ADA": "cardano",
    "DOT": "polkadot",
    "LINK": "chainlink",
    "LTC": "litecoin",
    "BCH": "bitcoin-cash",
    "EOS": "eos",
    "TRX": "tron",
    "BNB": "binancecoin",
    "SOL": "solana",
    "DOGE": "dogecoin"
}

# 업비트와 CoinGecko에서 모두 거래되는 코인들
SUPPORTED_COINS = {
    "BTC": {"upbit": "KRW-BTC", "coingecko": "bitcoin"},
    "ETH": {"upbit": "KRW-ETH", "coingecko": "ethereum"},
    "XRP": {"upbit": "KRW-XRP", "coingecko": "ripple"},
    "ADA": {"upbit": "KRW-ADA", "coingecko": "cardano"},
    "DOT": {"upbit": "KRW-DOT", "coingecko": "polkadot"},
    "LINK": {"upbit": "KRW-LINK", "coingecko": "chainlink"},
    "LTC": {"upbit": "KRW-LTC", "coingecko": "litecoin"},
    "BCH": {"upbit": "KRW-BCH", "coingecko": "bitcoin-cash"},
    "EOS": {"upbit": "KRW-EOS", "coingecko": "eos"},
    "TRX": {"upbit": "KRW-TRX", "coingecko": "tron"},
    "BNB": {"upbit": "KRW-BNB", "coingecko": "binancecoin"},
    "SOL": {"upbit": "KRW-SOL", "coingecko": "solana"},
    "DOGE": {"upbit": "KRW-DOGE", "coingecko": "dogecoin"}
}

HEADERS = {
    "User-Agent": "CryptoMarketMCP/1.0",
    "Accept": "application/json"
}

def test_usd_krw_rate():
    """환율 조회 함수 테스트"""
    print("=== 환율 조회 함수 테스트 ===")
    
    try:
        # Yahoo Finance 시도
        import yfinance as yf
        ticker = yf.Ticker("USDKRW=X")
        data = ticker.history(period="1d")
        if not data.empty:
            rate = data['Close'].iloc[-1]
            print(f"✅ Yahoo Finance 환율: {rate:.2f} KRW/USD")
            return rate, "Yahoo Finance"
    except Exception as e:
        print(f"❌ Yahoo Finance 실패: {e}")
    
    try:
        # Exchange Rate API 시도
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        rate = data["rates"]["KRW"]
        print(f"✅ Exchange Rate API 환율: {rate:.2f} KRW/USD")
        return rate, "Exchange Rate API"
    except Exception as e:
        print(f"❌ Exchange Rate API 실패: {e}")
    
    print("❌ 모든 환율 API 실패")
    return None, "모든 환율 API가 응답하지 않습니다"

def test_coingecko_price(symbol):
    """CoinGecko 가격 조회 테스트"""
    print(f"\\n=== CoinGecko {symbol} 가격 조회 테스트 ===")
    
    try:
        coin_id = COINGECKO_SYMBOL_MAPPING.get(symbol.upper())
        if not coin_id:
            print(f"❌ 지원하지 않는 심볼: {symbol}")
            return None
        
        print(f"✅ 심볼 매핑: {symbol} → {coin_id}")
        
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            'ids': coin_id,
            'vs_currencies': 'usd,krw',
            'include_24hr_change': 'true'
        }
        
        response = requests.get(url, params=params, headers=HEADERS, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        coin_data = data.get(coin_id, {})
        
        if coin_data:
            print(f"✅ CoinGecko 응답 성공:")
            print(f"  USD: ${coin_data.get('usd', 0):,.2f}")
            print(f"  KRW: ₩{coin_data.get('krw', 0):,.0f}")
            print(f"  24h 변화: {coin_data.get('usd_24h_change', 0):+.2f}%")
            return coin_data
        else:
            print(f"❌ 코인 데이터 없음: {coin_id}")
            return None
            
    except Exception as e:
        print(f"❌ CoinGecko API 오류: {e}")
        return None

def test_upbit_price(symbol):
    """업비트 가격 조회 테스트"""
    print(f"\\n=== 업비트 {symbol} 가격 조회 테스트 ===")
    
    try:
        upbit_symbol = SUPPORTED_COINS[symbol]["upbit"]
        print(f"✅ 업비트 심볼: {upbit_symbol}")
        
        url = f"https://api.upbit.com/v1/ticker?markets={upbit_symbol}"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        
        data = response.json()
        if data and len(data) > 0:
            coin_data = data[0]
            price = coin_data.get("trade_price", 0)
            print(f"✅ 업비트 응답 성공: ₩{price:,.0f}")
            return price
        else:
            print(f"❌ 업비트 데이터 없음")
            return None
            
    except Exception as e:
        print(f"❌ 업비트 API 오류: {e}")
        return None

def test_kimchi_premium_calculation():
    """김치 프리미엄 계산 테스트"""
    print("\\n=== 김치 프리미엄 계산 테스트 ===")
    
    # 1. 환율 조회
    exchange_rate, rate_source = test_usd_krw_rate()
    if exchange_rate is None:
        print("❌ 환율 조회 실패로 김치 프리미엄 계산 불가")
        return
    
    print(f"✅ 사용할 환율: {exchange_rate:.2f} KRW/USD ({rate_source})")
    
    # 2. BTC 테스트
    symbol = "BTC"
    
    # CoinGecko 가격 조회
    coingecko_data = test_coingecko_price(symbol)
    if coingecko_data is None:
        print("❌ CoinGecko 가격 조회 실패")
        return
    
    coingecko_usd = coingecko_data.get("usd", 0)
    coingecko_krw = coingecko_data.get("krw", 0)
    
    # 업비트 가격 조회
    upbit_krw = test_upbit_price(symbol)
    if upbit_krw is None:
        print("❌ 업비트 가격 조회 실패")
        return
    
    # 김치 프리미엄 계산
    print(f"\\n=== 김치 프리미엄 계산 결과 ===")
    print(f"업비트 가격: ₩{upbit_krw:,.0f}")
    print(f"CoinGecko USD: ${coingecko_usd:,.2f}")
    print(f"CoinGecko KRW: ₩{coingecko_krw:,.0f}")
    
    # 환율로 변환한 가격
    coingecko_krw_converted = coingecko_usd * exchange_rate
    print(f"환율 변환 가격: ₩{coingecko_krw_converted:,.0f}")
    
    # 프리미엄 계산
    premium_percent = ((upbit_krw - coingecko_krw_converted) / coingecko_krw_converted) * 100
    premium_amount = upbit_krw - coingecko_krw_converted
    
    print(f"\\n김치 프리미엄:")
    print(f"  금액: ₩{premium_amount:+,.0f}")
    print(f"  비율: {premium_percent:+.2f}%")
    
    if premium_percent > 0.5:
        status = "프리미엄"
    elif premium_percent < -0.5:
        status = "디스카운트"
    else:
        status = "균형"
    
    print(f"  상태: {status}")

if __name__ == "__main__":
    test_kimchi_premium_calculation()
    print("\\n🎉 김치 프리미엄 디버깅 완료!")
