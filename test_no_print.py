#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Print 문 제거 후 김치 프리미엄 함수 테스트
"""

import requests
import time
from datetime import datetime

def test_usd_krw_rate():
    """환율 조회 함수 테스트 (print 문 제거 버전)"""
    print("=== 환율 조회 함수 테스트 (Print 문 제거 버전) ===")
    
    # 1차: Yahoo Finance
    try:
        import yfinance as yf
        ticker = yf.Ticker("USDKRW=X")
        rate = ticker.history(period="1d", interval="1m")['Close'][-1]
        if 1000 <= rate <= 2000:
            print(f"✅ Yahoo Finance 환율: {rate:.2f} KRW/USD")
            return float(rate), "Yahoo Finance"
    except Exception as e:
        pass  # print 문 제거됨
    
    # 2차: Exchange Rate API
    try:
        response = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=5)
        if response.status_code == 200:
            rate = response.json()['rates']['KRW']
            if 1000 <= rate <= 2000:
                print(f"✅ Exchange Rate API 환율: {rate:.2f} KRW/USD")
                return float(rate), "Exchange Rate API"
    except Exception as e:
        pass  # print 문 제거됨
    
    print("❌ 모든 환율 API 실패")
    return None, "모든 환율 API가 응답하지 않습니다"

def test_upbit_prices():
    """업비트 가격 조회 테스트 (print 문 제거 버전)"""
    print("\\n=== 업비트 가격 조회 테스트 (Print 문 제거 버전) ===")
    
    try:
        symbols = ["BTC", "ETH"]
        markets = [f"KRW-{symbol}" for symbol in symbols]
        url = f"https://api.upbit.com/v1/ticker?markets={','.join(markets)}"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            result = {item['market'].replace('KRW-', ''): item['trade_price'] for item in data}
            print(f"✅ 업비트 가격 조회 성공: {result}")
            return result
        else:
            print("❌ 업비트 API 응답 실패")
            return None
    except Exception as e:
        return None  # print 문 제거됨

def test_kimchi_premium_logic():
    """김치 프리미엄 로직 테스트 (print 문 제거 버전)"""
    print("\\n=== 김치 프리미엄 로직 테스트 (Print 문 제거 버전) ===")
    
    try:
        # 심볼 파싱 및 검증
        symbols = "BTC,ETH"
        symbol_list = [s.strip().upper() for s in symbols.split(',')]
        valid_symbols = []
        
        SUPPORTED_COINS = {
            "BTC": {"upbit": "KRW-BTC", "coingecko": "bitcoin"},
            "ETH": {"upbit": "KRW-ETH", "coingecko": "ethereum"},
            "XRP": {"upbit": "KRW-XRP", "coingecko": "ripple"}
        }
        
        for symbol in symbol_list:
            if symbol in SUPPORTED_COINS:
                valid_symbols.append(symbol)
        
        print(f"유효한 심볼: {valid_symbols}")
        
        if not valid_symbols:
            return {"error": "유효한 심볼이 없습니다"}
        
        # 환율 조회
        exchange_rate, rate_source = test_usd_krw_rate()
        if exchange_rate is None:
            return {"error": "환율 조회 실패"}
        
        # 업비트 가격 조회
        upbit_prices = test_upbit_prices()
        if upbit_prices is None:
            return {"error": "업비트 가격 조회 실패"}
        
        # CoinGecko 가격 조회 (간단한 버전)
        coingecko_prices = {}
        for symbol in valid_symbols:
            try:
                coin_id = SUPPORTED_COINS[symbol]["coingecko"]
                url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=usd"
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                data = response.json()
                coingecko_prices[symbol] = data[coin_id]['usd']
                print(f"✅ CoinGecko {symbol}: ${data[coin_id]['usd']:,.2f}")
            except Exception as e:
                continue
        
        # 김치 프리미엄 계산
        coins_data = []
        for symbol in valid_symbols:
            if symbol in upbit_prices and symbol in coingecko_prices:
                upbit_krw = upbit_prices[symbol]
                coingecko_usd = coingecko_prices[symbol]
                coingecko_krw = coingecko_usd * exchange_rate
                
                premium_percent = ((upbit_krw - coingecko_krw) / coingecko_krw) * 100
                
                if premium_percent > 0.5:
                    status = "프리미엄"
                elif premium_percent < -0.5:
                    status = "디스카운트"
                else:
                    status = "균형"
                
                coin_data = {
                    "symbol": symbol,
                    "premium_percent": round(premium_percent, 2),
                    "status": status
                }
                
                coins_data.append(coin_data)
                print(f"✅ {symbol}: {premium_percent:+.2f}% ({status})")
        
        print(f"\\n✅ 김치 프리미엄 계산 성공! {len(coins_data)}개 코인")
        return {"status": "success", "coins": coins_data}
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        return {"error": f"테스트 실패: {str(e)}"}

if __name__ == "__main__":
    result = test_kimchi_premium_logic()
    print(f"\\n🎉 최종 결과: {result}")
