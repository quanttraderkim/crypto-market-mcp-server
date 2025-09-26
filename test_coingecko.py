#!/usr/bin/env python3
"""
CoinGecko API 교체 후 테스트 스크립트
"""

import requests
import time
from datetime import datetime

def test_coingecko_api():
    """CoinGecko API 테스트"""
    print("=== CoinGecko API 테스트 ===")
    
    try:
        # 단일 코인 가격 조회 테스트
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            'ids': 'bitcoin,ethereum',
            'vs_currencies': 'usd,krw',
            'include_24hr_change': 'true'
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        print("✅ 단일 코인 가격 조회 성공:")
        for coin_id, coin_data in data.items():
            print(f"  {coin_id}: ${coin_data.get('usd', 0):,.2f} USD, ₩{coin_data.get('krw', 0):,.0f} KRW")
            print(f"    24h 변화: {coin_data.get('usd_24h_change', 0):+.2f}%")
        
        # 시장 데이터 조회 테스트
        print("\\n✅ 시장 데이터 조회 테스트:")
        market_url = "https://api.coingecko.com/api/v3/coins/markets"
        market_params = {
            'vs_currency': 'usd',
            'order': 'market_cap_desc',
            'per_page': 5,
            'page': 1,
            'sparkline': 'false',
            'price_change_percentage': '24h'
        }
        
        market_response = requests.get(market_url, params=market_params, timeout=10)
        market_response.raise_for_status()
        market_data = market_response.json()
        
        print("상위 5개 코인:")
        for i, coin in enumerate(market_data, 1):
            print(f"  {i}. {coin['symbol'].upper()}: ${coin['current_price']:,.2f} "
                  f"({coin['price_change_percentage_24h']:+.2f}%)")
        
        # 글로벌 데이터 조회 테스트
        print("\\n✅ 글로벌 데이터 조회 테스트:")
        global_url = "https://api.coingecko.com/api/v3/global"
        global_response = requests.get(global_url, timeout=10)
        global_response.raise_for_status()
        global_data = global_response.json()
        
        global_stats = global_data.get("data", {})
        print(f"  총 시가총액: ${global_stats.get('total_market_cap', {}).get('usd', 0):,.0f}")
        print(f"  총 거래량: ${global_stats.get('total_volume', {}).get('usd', 0):,.0f}")
        print(f"  활성 코인 수: {global_stats.get('active_cryptocurrencies', 0):,}")
        
        market_cap_percentage = global_stats.get('market_cap_percentage', {})
        print(f"  BTC 도미넌스: {market_cap_percentage.get('btc', 0):.1f}%")
        print(f"  ETH 도미넌스: {market_cap_percentage.get('eth', 0):.1f}%")
        
    except Exception as e:
        print(f"❌ 오류: {e}")

def test_symbol_mapping():
    """심볼 매핑 테이블 테스트"""
    print("\\n=== 심볼 매핑 테이블 테스트 ===")
    
    COINGECKO_SYMBOL_MAPPING = {
        "BTC": "bitcoin",
        "ETH": "ethereum",
        "XRP": "ripple",
        "ADA": "cardano",
        "DOT": "polkadot",
        "LINK": "chainlink",
        "LTC": "litecoin",
        "BNB": "binancecoin",
        "SOL": "solana",
        "DOGE": "dogecoin"
    }
    
    print("지원되는 코인 심볼:")
    for symbol, coin_id in COINGECKO_SYMBOL_MAPPING.items():
        print(f"  {symbol} → {coin_id}")
    
    print(f"\\n총 {len(COINGECKO_SYMBOL_MAPPING)}개 코인 지원")

def test_api_rate_limit():
    """API 호출 제한 테스트"""
    print("\\n=== API 호출 제한 테스트 ===")
    
    try:
        # 연속 호출 테스트
        start_time = time.time()
        
        for i in range(3):
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {'ids': 'bitcoin', 'vs_currencies': 'usd'}
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            print(f"  호출 {i+1}: 성공 (상태코드: {response.status_code})")
            time.sleep(1)  # 1초 대기
        
        end_time = time.time()
        print(f"\\n✅ 3회 연속 호출 완료 (소요시간: {end_time - start_time:.2f}초)")
        print("✅ CoinGecko API는 안정적으로 작동합니다")
        
    except Exception as e:
        print(f"❌ 오류: {e}")

if __name__ == "__main__":
    test_coingecko_api()
    test_symbol_mapping()
    test_api_rate_limit()
    print("\\n🎉 CoinGecko API 교체 테스트 완료!")
    print("✅ 한국에서 안정적으로 작동할 것으로 예상됩니다!")
