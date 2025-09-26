#!/usr/bin/env python3
"""
수정된 김치 프리미엄 함수 테스트 스크립트
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# main.py에서 필요한 함수들 import
from main import get_usd_krw_rate, get_coingecko_price, get_upbit_prices, SUPPORTED_COINS

def test_kimchi_premium_logic():
    """김치 프리미엄 로직 테스트"""
    print("=== 수정된 김치 프리미엄 함수 로직 테스트 ===")
    
    # 1. 심볼 검증
    symbol = "BTC"
    print(f"\\n1. 심볼 검증: {symbol}")
    if symbol in SUPPORTED_COINS:
        print(f"✅ 지원되는 코인: {symbol}")
        print(f"   업비트: {SUPPORTED_COINS[symbol]['upbit']}")
        print(f"   CoinGecko: {SUPPORTED_COINS[symbol]['coingecko']}")
    else:
        print(f"❌ 지원되지 않는 코인: {symbol}")
        return
    
    # 2. 환율 조회
    print(f"\\n2. 환율 조회:")
    exchange_rate, rate_source = get_usd_krw_rate()
    if exchange_rate is None:
        print(f"❌ 환율 조회 실패: {rate_source}")
        return
    print(f"✅ 환율: {exchange_rate:.2f} KRW/USD ({rate_source})")
    
    # 3. 업비트 가격 조회
    print(f"\\n3. 업비트 가격 조회:")
    upbit_prices = get_upbit_prices([symbol])
    if upbit_prices is None:
        print(f"❌ 업비트 가격 조회 실패")
        return
    print(f"✅ 업비트 가격: {upbit_prices}")
    
    # 4. CoinGecko 가격 조회
    print(f"\\n4. CoinGecko 가격 조회:")
    try:
        coingecko_data = get_coingecko_price(symbol)
        if coingecko_data and "price_usd" in coingecko_data:
            print(f"✅ CoinGecko 데이터: {coingecko_data}")
            coingecko_usd = coingecko_data["price_usd"]
        else:
            print(f"❌ CoinGecko 데이터 없음")
            return
    except Exception as e:
        print(f"❌ CoinGecko 가격 조회 실패: {e}")
        return
    
    # 5. 김치 프리미엄 계산
    print(f"\\n5. 김치 프리미엄 계산:")
    if symbol in upbit_prices:
        upbit_krw = upbit_prices[symbol]
        coingecko_krw = coingecko_usd * exchange_rate
        
        premium_percent = ((upbit_krw - coingecko_krw) / coingecko_krw) * 100
        premium_amount = upbit_krw - coingecko_krw
        
        print(f"업비트 가격: ₩{upbit_krw:,.0f}")
        print(f"CoinGecko USD: ${coingecko_usd:,.2f}")
        print(f"CoinGecko KRW: ₩{coingecko_krw:,.0f}")
        print(f"프리미엄: ₩{premium_amount:+,.0f} ({premium_percent:+.2f}%)")
        
        if premium_percent > 0.5:
            status = "프리미엄"
        elif premium_percent < -0.5:
            status = "디스카운트"
        else:
            status = "균형"
        
        print(f"상태: {status}")
        print(f"✅ 김치 프리미엄 계산 성공!")
    else:
        print(f"❌ 업비트 가격 데이터 없음")

def test_multiple_coins():
    """여러 코인 테스트"""
    print(f"\\n=== 여러 코인 김치 프리미엄 테스트 ===")
    
    symbols = ["BTC", "ETH", "XRP"]
    valid_symbols = []
    
    for symbol in symbols:
        if symbol in SUPPORTED_COINS:
            valid_symbols.append(symbol)
            print(f"✅ {symbol}: 지원됨")
        else:
            print(f"❌ {symbol}: 지원되지 않음")
    
    if not valid_symbols:
        print("❌ 유효한 코인이 없습니다")
        return
    
    # 환율 조회
    exchange_rate, rate_source = get_usd_krw_rate()
    if exchange_rate is None:
        print(f"❌ 환율 조회 실패")
        return
    
    # 업비트 가격 조회
    upbit_prices = get_upbit_prices(valid_symbols)
    if upbit_prices is None:
        print(f"❌ 업비트 가격 조회 실패")
        return
    
    print(f"\\n업비트 가격:")
    for symbol, price in upbit_prices.items():
        print(f"  {symbol}: ₩{price:,.0f}")
    
    # CoinGecko 가격 조회
    coingecko_prices = {}
    for symbol in valid_symbols:
        try:
            coingecko_data = get_coingecko_price(symbol)
            if coingecko_data and "price_usd" in coingecko_data:
                coingecko_prices[symbol] = coingecko_data["price_usd"]
                print(f"✅ CoinGecko {symbol}: ${coingecko_data['price_usd']:,.2f}")
            else:
                print(f"❌ CoinGecko {symbol}: 데이터 없음")
        except Exception as e:
            print(f"❌ CoinGecko {symbol}: {e}")
    
    # 김치 프리미엄 계산
    print(f"\\n김치 프리미엄 결과:")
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
            
            print(f"  {symbol}: {premium_percent:+.2f}% ({status})")

if __name__ == "__main__":
    test_kimchi_premium_logic()
    test_multiple_coins()
    print("\\n🎉 김치 프리미엄 함수 테스트 완료!")
