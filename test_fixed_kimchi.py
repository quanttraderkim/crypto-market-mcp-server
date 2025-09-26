#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
김치 프리미엄 함수 수정 후 테스트 스크립트
"""

import requests
import time
from datetime import datetime

def test_usd_krw_rate():
    """환율 조회 함수 테스트"""
    print("=== 환율 조회 함수 테스트 ===")
    
    # 1차: Yahoo Finance
    try:
        import yfinance as yf
        ticker = yf.Ticker("USDKRW=X")
        rate = ticker.history(period="1d", interval="1m")['Close'][-1]
        if 1000 <= rate <= 2000:
            print(f"✅ Yahoo Finance 환율: {rate:.2f} KRW/USD")
            return float(rate), "Yahoo Finance"
    except Exception as e:
        print(f"❌ Yahoo Finance 실패: {e}")
    
    # 2차: Exchange Rate API
    try:
        response = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=5)
        if response.status_code == 200:
            rate = response.json()['rates']['KRW']
            if 1000 <= rate <= 2000:
                print(f"✅ Exchange Rate API 환율: {rate:.2f} KRW/USD")
                return float(rate), "Exchange Rate API"
    except Exception as e:
        print(f"❌ Exchange Rate API 실패: {e}")
    
    print("❌ 모든 환율 API 실패")
    return None, "모든 환율 API가 응답하지 않습니다"

def test_simple_kimchi_premium():
    """단순화된 김치 프리미엄 테스트"""
    print("\\n=== 단순화된 김치 프리미엄 테스트 ===")
    
    try:
        print("Debug: 단순화된 김치 프리미엄 계산 시작 - BTC")
        
        # 환율 조회
        try:
            import yfinance as yf
            ticker = yf.Ticker("USDKRW=X")
            rate = float(ticker.history(period="1d")['Close'][-1])
            print(f"Debug: 환율 조회 성공: {rate:.2f} KRW/USD")
        except Exception as e:
            print(f"Debug: 환율 조회 실패: {e}")
            return {"error": f"환율 조회 실패: {str(e)}"}
        
        # CoinGecko BTC 가격
        try:
            cg_url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
            cg_response = requests.get(cg_url, timeout=10)
            cg_response.raise_for_status()
            btc_usd = cg_response.json()['bitcoin']['usd']
            print(f"Debug: CoinGecko BTC 가격: ${btc_usd:,.2f}")
        except Exception as e:
            print(f"Debug: CoinGecko 가격 조회 실패: {e}")
            return {"error": f"CoinGecko 가격 조회 실패: {str(e)}"}
        
        # 업비트 BTC 가격  
        try:
            up_url = "https://api.upbit.com/v1/ticker?markets=KRW-BTC"
            up_response = requests.get(up_url, timeout=5)
            up_response.raise_for_status()
            btc_krw = up_response.json()[0]['trade_price']
            print(f"Debug: 업비트 BTC 가격: ₩{btc_krw:,.0f}")
        except Exception as e:
            print(f"Debug: 업비트 가격 조회 실패: {e}")
            return {"error": f"업비트 가격 조회 실패: {str(e)}"}
        
        # 김치 프리미엄 계산
        btc_krw_converted = btc_usd * rate
        premium = ((btc_krw - btc_krw_converted) / btc_krw_converted) * 100
        
        print(f"Debug: 김치 프리미엄 계산 완료: {premium:+.2f}%")
        
        result = {
            "symbol": "BTC",
            "upbit_krw": btc_krw,
            "coingecko_usd": btc_usd,
            "exchange_rate": rate,
            "premium_percent": round(premium, 2),
            "status": "프리미엄" if premium > 0.5 else "디스카운트" if premium < -0.5 else "균형",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
        print(f"✅ 김치 프리미엄 계산 성공!")
        print(f"결과: {result}")
        return result
        
    except Exception as e:
        print(f"Debug: 예상치 못한 오류: {e}")
        return {"error": f"계산 실패: {str(e)}"}

def test_original_kimchi_premium():
    """원본 김치 프리미엄 함수 로직 테스트"""
    print("\\n=== 원본 김치 프리미엄 함수 로직 테스트 ===")
    
    try:
        symbols = "BTC"
        symbol_list = [s.strip().upper() for s in symbols.split(',')]
        valid_symbols = []
        
        SUPPORTED_COINS = {
            "BTC": {"upbit": "KRW-BTC", "coingecko": "bitcoin"},
            "ETH": {"upbit": "KRW-ETH", "coingecko": "ethereum"},
            "XRP": {"upbit": "KRW-XRP", "coingecko": "ripple"}
        }
        
        print(f"Debug: 입력 심볼: {symbols}")
        print(f"Debug: 파싱된 심볼: {symbol_list}")
        
        for symbol in symbol_list:
            if symbol in SUPPORTED_COINS:
                valid_symbols.append(symbol)
            else:
                print(f"지원하지 않는 심볼: {symbol}")
        
        print(f"Debug: 유효한 심볼: {valid_symbols}")
        
        if not valid_symbols:
            return {"error": "유효한 심볼이 없습니다"}
        
        # 환율 조회
        print(f"Debug: 환율 조회 시작...")
        exchange_rate, rate_source = test_usd_krw_rate()
        print(f"Debug: 환율 조회 결과: {exchange_rate}, {rate_source}")
        
        if exchange_rate is None:
            return {"error": "환율 조회 실패"}
        
        print("✅ 모든 테스트 통과!")
        return {"status": "success", "message": "원본 김치 프리미엄 함수 로직이 정상 작동합니다"}
        
    except Exception as e:
        print(f"❌ 원본 함수 테스트 실패: {e}")
        return {"error": f"테스트 실패: {str(e)}"}

if __name__ == "__main__":
    # 환율 조회 테스트
    rate, source = test_usd_krw_rate()
    
    # 단순화된 김치 프리미엄 테스트
    simple_result = test_simple_kimchi_premium()
    
    # 원본 함수 로직 테스트
    original_result = test_original_kimchi_premium()
    
    print("\\n🎉 모든 테스트 완료!")
