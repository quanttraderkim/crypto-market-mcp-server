#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Crypto Market MCP Server
암호화폐 시장 정보 제공 서버
"""

import requests
import time
from datetime import datetime
from typing import Dict, Any
from fastmcp import FastMCP

# FastMCP 서버 초기화
mcp = FastMCP("Crypto Market MCP Server")

# CoinGecko API 기본 설정
COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"
USD_TO_KRW_RATE = 1340  # 고정 환율 (원/달러)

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
    "DOGE": "dogecoin",
    "MATIC": "matic-network",
    "AVAX": "avalanche-2",
    "ATOM": "cosmos",
    "NEAR": "near",
    "ALGO": "algorand",
    "VET": "vechain",
    "ICP": "internet-computer",
    "FTM": "fantom",
    "MANA": "decentraland",
    "SAND": "the-sandbox",
    "AXS": "axie-infinity",
    "CHZ": "chiliz",
    "ENJ": "enjincoin",
    "BAT": "basic-attention-token",
    "ZEC": "zcash",
    "DASH": "dash",
    "XMR": "monero",
    "ETC": "ethereum-classic",
    "XTZ": "tezos",
    "FIL": "filecoin",
    "AAVE": "aave",
    "UNI": "uniswap",
    "SUSHI": "sushi",
    "COMP": "compound-governance-token",
    "MKR": "maker",
    "YFI": "yearn-finance",
    "SNX": "havven",
    "CRV": "curve-dao-token",
    "1INCH": "1inch",
    "CAKE": "pancakeswap-token",
    "SHIB": "shiba-inu"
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

# API 요청 헤더 설정
HEADERS = {
    "User-Agent": "CryptoMarketMCP/1.0",
    "Accept": "application/json"
}

def get_coingecko_price(symbol: str) -> Dict[str, Any]:
    """CoinGecko에서 특정 코인의 현재 가격을 조회합니다.
    
    Args:
        symbol: 코인 심볼 (예: BTC, ETH)
    
    Returns:
        dict: 가격 정보 또는 None (실패시)
    
    Raises:
        ValueError: 잘못된 심볼
        requests.RequestException: API 요청 실패
    """
    try:
        # 심볼을 CoinGecko ID로 변환
        coin_id = COINGECKO_SYMBOL_MAPPING.get(symbol.upper())
        if not coin_id:
            raise ValueError(f"지원하지 않는 코인 심볼: {symbol}")
        
        url = f"{COINGECKO_BASE_URL}/simple/price"
        params = {
            'ids': coin_id,
            'vs_currencies': 'usd,krw',
            'include_24hr_change': 'true'
        }
        
        response = requests.get(url, params=params, headers=HEADERS, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        coin_data = data.get(coin_id, {})
        
        return {
            "symbol": symbol.upper(),
            "price_usd": coin_data.get("usd", 0),
            "price_krw": coin_data.get("krw", 0),
            "change_24h": coin_data.get("usd_24h_change", 0),
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
    except requests.exceptions.Timeout:
        raise requests.RequestException("CoinGecko API 요청 시간이 초과되었습니다. (10초)")
    except requests.exceptions.ConnectionError:
        raise requests.RequestException("CoinGecko API에 연결할 수 없습니다.")
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 400:
            raise ValueError(f"잘못된 코인 심볼: {symbol}")
        raise requests.RequestException(f"CoinGecko API 오류 발생: {e.response.status_code}")

def get_usd_krw_rate() -> tuple:
    """실시간 USD/KRW 환율을 조회합니다 (2단계 시도)
    
    Returns:
        tuple: (환율, 데이터소스) 또는 (None, 에러메시지)
    """
    
    # 1차: Yahoo Finance (yfinance) - 이미 설치된 패키지 활용
    try:
        import yfinance as yf
        ticker = yf.Ticker("USDKRW=X")
        rate = ticker.history(period="1d", interval="1m")['Close'][-1]
        if 1000 <= rate <= 2000:  # 합리적 환율 범위 체크
            return float(rate), "Yahoo Finance"
    except Exception as e:
        print(f"Yahoo Finance 환율 조회 실패: {e}")
    
    # 2차: Exchange Rate API
    try:
        response = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=5)
        if response.status_code == 200:
            rate = response.json()['rates']['KRW']
            if 1000 <= rate <= 2000:  # 합리적 환율 범위 체크
                return float(rate), "Exchange Rate API"
    except Exception as e:
        print(f"Exchange Rate API 조회 실패: {e}")
    
    # 모든 시도 실패
    return None, "모든 환율 API가 응답하지 않습니다"

def get_fear_greed_data() -> Dict[str, Any]:
    """Alternative.me API에서 공포&탐욕 지수 데이터를 조회합니다.
    
    Returns:
        dict: 공포&탐욕 지수 데이터 또는 None (실패시)
    
    Raises:
        requests.RequestException: API 요청 실패시
    """
    try:
        # 현재 지수 조회
        current_url = "https://api.alternative.me/fng/?limit=1"
        current_response = requests.get(current_url, headers=HEADERS, timeout=5)
        current_response.raise_for_status()
        current_data = current_response.json()
        
        # 과거 데이터 조회 (30일)
        history_url = "https://api.alternative.me/fng/?limit=30"
        history_response = requests.get(history_url, headers=HEADERS, timeout=5)
        history_response.raise_for_status()
        history_data = history_response.json()
        
        return {
            "current": current_data,
            "history": history_data
        }
        
    except requests.exceptions.Timeout:
        raise requests.RequestException("공포&탐욕 지수 API 요청 시간이 초과되었습니다. (5초)")
    except requests.exceptions.ConnectionError:
        raise requests.RequestException("Alternative.me API에 연결할 수 없습니다.")
    except requests.exceptions.HTTPError as e:
        raise requests.RequestException(f"공포&탐욕 지수 API 오류 발생: {e.response.status_code}")

def classify_fear_greed(value: int) -> tuple:
    """공포&탐욕 지수를 분류하고 설명을 반환합니다"""
    if value <= 24:
        return "극도의 공포", "매우 강한 매수 신호일 수 있습니다"
    elif value <= 44:
        return "공포", "시장이 공포 상태입니다. 매수 기회일 수 있습니다"
    elif value <= 55:
        return "중립", "시장이 균형 상태입니다"
    elif value <= 75:
        return "탐욕", "시장이 탐욕 상태입니다. 주의가 필요합니다"
    else:
        return "극도의 탐욕", "매우 위험한 수준입니다. 매도를 고려해보세요"

def analyze_market_phase(btc_dominance: float) -> tuple:
    """BTC 도미넌스 기반 시장 단계 분석"""
    if btc_dominance > 50:
        return "비트코인 강세장", "비트코인이 시장을 주도하고 있습니다"
    elif btc_dominance < 35:
        return "알트코인 시즌", "알트코인들이 강세를 보이고 있습니다"
    else:
        return "균형", "비트코인과 알트코인이 균형을 이루고 있습니다"

def get_upbit_prices(symbols: list) -> dict:
    """업비트에서 원화 기준 코인 가격들을 조회합니다"""
    try:
        markets = ",".join([f"KRW-{symbol}" for symbol in symbols])
        url = f"https://api.upbit.com/v1/ticker?markets={markets}"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            return {item['market'].replace('KRW-', ''): item['trade_price'] for item in data}
        else:
            return None
    except Exception as e:
        print(f"업비트 API 오류: {e}")
        return None

def get_coingecko_market_data() -> Dict[str, Any]:
    """CoinGecko API에서 시장 데이터를 조회합니다.
    
    Returns:
        dict: CoinGecko API 응답 데이터 (리스트 형태)
    
    Raises:
        requests.RequestException: API 요청 실패시
    """
    try:
        url = f"{COINGECKO_BASE_URL}/coins/markets"
        params = {
            'vs_currency': 'usd',
            'order': 'market_cap_desc',
            'per_page': 100,
            'page': 1,
            'sparkline': 'false',
            'price_change_percentage': '24h'
        }
        
        response = requests.get(url, params=params, headers=HEADERS, timeout=10)
        response.raise_for_status()
        
        return response.json()
        
    except requests.exceptions.Timeout:
        raise requests.RequestException("CoinGecko API 요청 시간이 초과되었습니다. (10초)")
    except requests.exceptions.ConnectionError:
        raise requests.RequestException("CoinGecko API에 연결할 수 없습니다.")
    except requests.exceptions.HTTPError as e:
        raise requests.RequestException(f"CoinGecko API 오류 발생: {e.response.status_code}")

def get_coingecko_global_data() -> Dict[str, Any]:
    """CoinGecko API에서 글로벌 시장 데이터를 조회합니다.
    
    Returns:
        dict: 글로벌 시장 데이터
    
    Raises:
        requests.RequestException: API 요청 실패시
    """
    try:
        url = f"{COINGECKO_BASE_URL}/global"
        
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        
        return response.json()
        
    except requests.exceptions.Timeout:
        raise requests.RequestException("CoinGecko 글로벌 API 요청 시간이 초과되었습니다. (10초)")
    except requests.exceptions.ConnectionError:
        raise requests.RequestException("CoinGecko 글로벌 API에 연결할 수 없습니다.")
    except requests.exceptions.HTTPError as e:
        raise requests.RequestException(f"CoinGecko 글로벌 API 오류 발생: {e.response.status_code}")

@mcp.tool
def get_coin_price(symbol: str) -> Dict[str, Any]:
    """특정 암호화폐의 현재 가격을 조회합니다.
    
    Args:
        symbol: 암호화폐 심볼 (예: BTC, ETH, ADA)
    
    Returns:
        dict: {
            "symbol": "BTC",
            "price": 43250.50,
            "price_krw": 57825000,  # 원화 환산 (USD*1340 가정)
            "timestamp": "2025-09-26T10:30:00Z"
        }
    """
    try:
        # CoinGecko API에서 가격 정보 조회
        coingecko_data = get_coingecko_price(symbol)
        
        # 가격 정보 파싱
        price_usd = coingecko_data["price_usd"]
        price_krw = coingecko_data["price_krw"]
        
        # 현재 시간 생성
        current_time = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        
        # 결과 반환
        result = {
            "symbol": coingecko_data["symbol"],
            "price": price_usd,
            "price_krw": price_krw,
            "timestamp": current_time
        }
        
        return result
        
    except ValueError as e:
        # 잘못된 심볼이나 형식 오류
        return {
            "error": "입력 오류",
            "message": str(e),
            "symbol": symbol,
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
    except requests.RequestException as e:
        # API 연결 오류
        return {
            "error": "API 오류",
            "message": str(e),
            "symbol": symbol,
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
    except Exception as e:
        # 기타 예상치 못한 오류
        return {
            "error": "시스템 오류",
            "message": f"예상치 못한 오류가 발생했습니다: {str(e)}",
            "symbol": symbol,
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }

@mcp.tool
def get_top_gainers(limit: int = 10) -> Dict[str, Any]:
    """24시간 기준 가장 많이 상승한 암호화폐 목록을 조회합니다.
    
    Args:
        limit: 조회할 코인 개수 (기본값: 10, 최대: 20)
    
    Returns:
        dict: {
            "title": "24시간 급등 코인 TOP 10",
            "timestamp": "2025-09-26T10:30:00Z",
            "gainers": [
                {
                    "rank": 1,
                    "symbol": "ASTUSDT",
                    "price": 0.1250,
                    "change_percent": 45.67,
                    "volume_24h": 12500000
                },
                ...
            ]
        }
    """
    try:
        # limit 매개변수 검증
        if not isinstance(limit, int) or limit < 1 or limit > 20:
            return {
                "error": "입력 오류",
                "message": "limit은 1-20 사이의 정수여야 합니다.",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            }
        
        # CoinGecko API에서 시장 데이터 조회
        market_data = get_coingecko_market_data()
        
        # 유효한 데이터만 필터링
        valid_coins = []
        for coin in market_data:
            try:
                symbol = coin.get("symbol", "").upper()
                change_percent = coin.get("price_change_percentage_24h", 0)
                volume_24h = coin.get("total_volume", 0)
                price = coin.get("current_price", 0)
                market_cap = coin.get("market_cap", 0)
                
                # 최소 거래량 및 시가총액 필터링
                if volume_24h >= 100000 and price > 0 and market_cap >= 1000000:
                    valid_coins.append({
                        "symbol": symbol,
                        "price": price,
                        "change_percent": change_percent,
                        "volume_24h": volume_24h,
                        "market_cap": market_cap
                    })
            except (ValueError, TypeError):
                continue
        
        # 변동률 기준으로 내림차순 정렬 (급등 코인)
        valid_coins.sort(key=lambda x: x["change_percent"], reverse=True)
        
        # 상위 N개 선택
        top_gainers = valid_coins[:limit]
        
        # 순위 추가
        for i, gainer in enumerate(top_gainers, 1):
            gainer["rank"] = i
        
        # 결과 반환
        result = {
            "title": f"24시간 급등 코인 TOP {limit}",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "gainers": top_gainers
        }
        
        return result
        
    except requests.RequestException as e:
        # API 연결 오류
        return {
            "error": "API 오류",
            "message": str(e),
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
    except Exception as e:
        # 기타 예상치 못한 오류
        return {
            "error": "시스템 오류",
            "message": f"예상치 못한 오류가 발생했습니다: {str(e)}",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }

@mcp.tool
def get_top_losers(limit: int = 10) -> Dict[str, Any]:
    """24시간 기준 가장 많이 하락한 암호화폐 목록을 조회합니다.
    
    Args:
        limit: 조회할 코인 개수 (기본값: 10, 최대: 20)
    
    Returns:
        dict: {
            "title": "24시간 급락 코인 TOP 10", 
            "timestamp": "2025-09-26T10:30:00Z",
            "losers": [
                {
                    "rank": 1,
                    "symbol": "XRPUSDT",
                    "price": 0.5890,
                    "change_percent": -12.45,
                    "volume_24h": 8900000
                },
                ...
            ]
        }
    """
    try:
        # limit 매개변수 검증
        if not isinstance(limit, int) or limit < 1 or limit > 20:
            return {
                "error": "입력 오류",
                "message": "limit은 1-20 사이의 정수여야 합니다.",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            }
        
        # CoinGecko API에서 시장 데이터 조회
        market_data = get_coingecko_market_data()
        
        # 유효한 데이터만 필터링
        valid_coins = []
        for coin in market_data:
            try:
                symbol = coin.get("symbol", "").upper()
                change_percent = coin.get("price_change_percentage_24h", 0)
                volume_24h = coin.get("total_volume", 0)
                price = coin.get("current_price", 0)
                market_cap = coin.get("market_cap", 0)
                
                # 최소 거래량 및 시가총액 필터링
                if volume_24h >= 100000 and price > 0 and market_cap >= 1000000:
                    valid_coins.append({
                        "symbol": symbol,
                        "price": price,
                        "change_percent": change_percent,
                        "volume_24h": volume_24h,
                        "market_cap": market_cap
                    })
            except (ValueError, TypeError):
                continue
        
        # 변동률 기준으로 오름차순 정렬 (급락 코인)
        valid_coins.sort(key=lambda x: x["change_percent"])
        
        # 상위 N개 선택
        top_losers = valid_coins[:limit]
        
        # 순위 추가
        for i, loser in enumerate(top_losers, 1):
            loser["rank"] = i
        
        # 결과 반환
        result = {
            "title": f"24시간 급락 코인 TOP {limit}",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "losers": top_losers
        }
        
        return result
        
    except requests.RequestException as e:
        # API 연결 오류
        return {
            "error": "API 오류",
            "message": str(e),
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
    except Exception as e:
        # 기타 예상치 못한 오류
        return {
            "error": "시스템 오류",
            "message": f"예상치 못한 오류가 발생했습니다: {str(e)}",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }

@mcp.tool
def get_market_overview() -> Dict[str, Any]:
    """전체 암호화폐 시장의 요약 정보를 제공합니다.
    
    Returns:
        dict: {
            "title": "암호화폐 시장 현황",
            "timestamp": "2025-09-26T10:30:00Z",
            "market_summary": {
                "total_coins": 2000,
                "total_volume_24h": 45000000000,
                "avg_change_24h": 2.34,
                "coins_up": 1200,
                "coins_down": 800
            },
            "top_3_by_volume": [
                {"symbol": "BTCUSDT", "volume": 15000000000},
                {"symbol": "ETHUSDT", "volume": 8500000000},
                {"symbol": "BNBUSDT", "volume": 2100000000}
            ]
        }
    """
    try:
        # CoinGecko API에서 글로벌 데이터 조회
        global_data = get_coingecko_global_data()
        market_data = get_coingecko_market_data()
        
        # 글로벌 데이터 파싱
        global_stats = global_data.get("data", {})
        total_market_cap = global_stats.get("total_market_cap", {}).get("usd", 0)
        total_volume = global_stats.get("total_volume", {}).get("usd", 0)
        active_cryptocurrencies = global_stats.get("active_cryptocurrencies", 0)
        market_cap_change = global_stats.get("market_cap_change_percentage_24h_usd", 0)
        
        # 시장 데이터 분석
        coins_up = 0
        coins_down = 0
        total_change = 0
        valid_coins = 0
        
        # 거래량 기준 상위 3개 코인 찾기
        top_volume_coins = []
        
        for coin in market_data:
            try:
                symbol = coin.get("symbol", "").upper()
                change_percent = coin.get("price_change_percentage_24h", 0)
                volume_24h = coin.get("total_volume", 0)
                price = coin.get("current_price", 0)
                market_cap = coin.get("market_cap", 0)
                
                # 최소 거래량 및 시가총액 필터링
                if volume_24h >= 10000 and price > 0 and market_cap >= 1000000:
                    valid_coins += 1
                    total_change += change_percent
                    
                    if change_percent > 0:
                        coins_up += 1
                    elif change_percent < 0:
                        coins_down += 1
                    
                    # 거래량 기준 상위 코인 추적
                    top_volume_coins.append({
                        "symbol": symbol,
                        "volume": volume_24h
                    })
                    
            except (ValueError, TypeError):
                continue
        
        # 거래량 기준으로 정렬하여 상위 3개 선택
        top_volume_coins.sort(key=lambda x: x["volume"], reverse=True)
        top_3_by_volume = top_volume_coins[:3]
        
        # 평균 변동률 계산
        avg_change = total_change / valid_coins if valid_coins > 0 else 0
        
        # 시장 요약 정보
        market_summary = {
            "total_coins": valid_coins,
            "total_volume_24h": int(total_volume),
            "avg_change_24h": round(avg_change, 2),
            "coins_up": coins_up,
            "coins_down": coins_down
        }
        
        # 결과 반환
        result = {
            "title": "암호화폐 시장 현황",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "market_summary": market_summary,
            "top_3_by_volume": top_3_by_volume
        }
        
        return result
        
    except requests.RequestException as e:
        # API 연결 오류
        return {
            "error": "API 오류",
            "message": str(e),
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
    except Exception as e:
        # 기타 예상치 못한 오류
        return {
            "error": "시스템 오류",
            "message": f"예상치 못한 오류가 발생했습니다: {str(e)}",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }

@mcp.tool
def get_kimchi_premium(symbols: str = "BTC,ETH,XRP") -> Dict[str, Any]:
    """한국 거래소(업비트)와 바이낸스 간의 김치 프리미엄을 계산합니다.
    
    Args:
        symbols: 조회할 코인 심볼들 (쉼표로 구분, 예: "BTC,ETH,XRP")
    
    Returns:
        dict: 성공시 - {
            "title": "김치 프리미엄 현황",
            "timestamp": "2025-09-26T10:30:00Z",
            "exchange_rate_info": {
                "rate": 1412.88,
                "source": "Yahoo Finance",
                "description": "1 USD = 1,412.88 KRW 기준으로 계산",
                "last_updated": "실시간"
            },
            "coins": [
                {
                    "symbol": "BTC",
                    "upbit_price_krw": 158390000,
                    "binance_price_usd": 109559.92,
                    "binance_price_krw": 154795020,
                    "premium_percent": 2.32,
                    "premium_amount_krw": 3594980,
                    "status": "프리미엄",
                    "calculation_detail": "업비트 158,390,000원 - 바이낸스 154,795,020원 = +3,594,980원 (+2.32%)"
                }
            ],
            "summary": {
                "avg_premium": 2.31,
                "max_premium": 2.32,
                "min_premium": 2.29,
                "calculation_note": "모든 계산은 실시간 환율 1,412.88원/달러 기준입니다"
            }
        }
        
        실패시 - {
            "error": "환율 정보를 가져올 수 없어 김치 프리미엄을 계산할 수 없습니다",
            "details": "Yahoo Finance와 Exchange Rate API 모두 응답하지 않습니다",
            "timestamp": "2025-09-26T10:30:00Z",
            "suggestion": "잠시 후 다시 시도해보세요"
        }
    """
    try:
        # 심볼 파싱 및 검증
        symbol_list = [s.strip().upper() for s in symbols.split(',')]
        valid_symbols = []
        
        print(f"Debug: 입력 심볼: {symbols}")
        print(f"Debug: 파싱된 심볼: {symbol_list}")
        
        for symbol in symbol_list:
            if symbol in SUPPORTED_COINS:
                valid_symbols.append(symbol)
            else:
                print(f"지원하지 않는 심볼: {symbol}")
        
        print(f"Debug: 유효한 심볼: {valid_symbols}")
        
        if not valid_symbols:
            return {
                "error": "입력 오류",
                "message": f"지원하지 않는 심볼입니다. 지원 코인: {', '.join(SUPPORTED_COINS.keys())}",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            }
        
        # 환율 조회 (가장 중요!)
        print(f"Debug: 환율 조회 시작...")
        exchange_rate, rate_source = get_usd_krw_rate()
        print(f"Debug: 환율 조회 결과: {exchange_rate}, {rate_source}")
        
        if exchange_rate is None:
            return {
                "error": "환율 정보를 가져올 수 없어 김치 프리미엄을 계산할 수 없습니다",
                "details": rate_source,
                "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                "suggestion": "잠시 후 다시 시도해보세요"
            }
        
        # 업비트 가격 조회
        print(f"Debug: 업비트 가격 조회 시작...")
        upbit_prices = get_upbit_prices(valid_symbols)
        print(f"Debug: 업비트 가격 조회 결과: {upbit_prices}")
        
        if upbit_prices is None:
            return {
                "error": "업비트 API 오류",
                "message": "업비트에서 가격 정보를 가져올 수 없습니다",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            }
        
        # CoinGecko 가격 조회
        print(f"Debug: CoinGecko 가격 조회 시작...")
        coingecko_prices = {}
        for symbol in valid_symbols:
            try:
                coingecko_data = get_coingecko_price(symbol)
                if coingecko_data and "price_usd" in coingecko_data:
                    coingecko_prices[symbol] = coingecko_data["price_usd"]
                    print(f"Debug: CoinGecko {symbol}: ${coingecko_data['price_usd']:,.2f}")
                else:
                    print(f"Debug: CoinGecko {symbol}: 데이터 없음")
            except Exception as e:
                print(f"CoinGecko {symbol} 가격 조회 실패: {e}")
                continue
        
        print(f"Debug: CoinGecko 가격 조회 결과: {coingecko_prices}")
        
        # 김치 프리미엄 계산
        coins_data = []
        premiums = []
        
        for symbol in valid_symbols:
            if symbol in upbit_prices and symbol in coingecko_prices:
                upbit_krw = upbit_prices[symbol]
                coingecko_usd = coingecko_prices[symbol]
                coingecko_krw = coingecko_usd * exchange_rate
                
                # 프리미엄 계산
                premium_percent = ((upbit_krw - coingecko_krw) / coingecko_krw) * 100
                premium_amount = upbit_krw - coingecko_krw
                
                # 상태 분류
                if premium_percent > 0.5:
                    status = "프리미엄"
                elif premium_percent < -0.5:
                    status = "디스카운트"
                else:
                    status = "균형"
                
                coin_data = {
                    "symbol": symbol,
                    "upbit_price_krw": int(upbit_krw),
                    "binance_price_usd": coingecko_usd,
                    "binance_price_krw": int(coingecko_krw),
                    "premium_percent": round(premium_percent, 2),
                    "premium_amount_krw": int(premium_amount),
                    "status": status,
                    "calculation_detail": f"업비트 {upbit_krw:,.0f}원 - CoinGecko {coingecko_krw:,.0f}원 = {premium_amount:+,.0f}원 ({premium_percent:+.2f}%)"
                }
                
                coins_data.append(coin_data)
                premiums.append(premium_percent)
        
        if not coins_data:
            return {
                "error": "데이터 부족",
                "message": "유효한 가격 데이터를 찾을 수 없습니다",
                "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            }
        
        # 요약 통계 계산
        avg_premium = sum(premiums) / len(premiums)
        max_premium = max(premiums)
        min_premium = min(premiums)
        
        summary = {
            "avg_premium": round(avg_premium, 2),
            "max_premium": round(max_premium, 2),
            "min_premium": round(min_premium, 2),
            "calculation_note": f"모든 계산은 실시간 환율 {exchange_rate:,.2f}원/달러 기준입니다"
        }
        
        # 결과 반환
        result = {
            "title": "김치 프리미엄 현황",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "exchange_rate_info": {
                "rate": exchange_rate,
                "source": rate_source,
                "description": f"1 USD = {exchange_rate:,.2f} KRW 기준으로 계산",
                "last_updated": "실시간"
            },
            "coins": coins_data,
            "summary": summary
        }
        
        return result
        
    except requests.RequestException as e:
        # API 연결 오류
        return {
            "error": "API 오류",
            "message": str(e),
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
    except Exception as e:
        # 기타 예상치 못한 오류
        return {
            "error": "시스템 오류",
            "message": f"예상치 못한 오류가 발생했습니다: {str(e)}",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }

@mcp.tool
def get_fear_greed_index() -> Dict[str, Any]:
    """암호화폐 시장의 공포&탐욕 지수를 조회합니다.
    
    Returns:
        dict: 성공시 - {
            "title": "암호화폐 공포&탐욕 지수",
            "timestamp": "2025-09-26T10:30:00Z",
            "current": {
                "value": 45,
                "classification": "공포",
                "description": "시장이 공포 상태입니다. 매수 기회일 수 있습니다."
            },
            "history": {
                "yesterday": {"value": 42, "classification": "공포"},
                "last_week": {"value": 38, "classification": "극도의 공포"},
                "last_month": {"value": 55, "classification": "중립"}
            },
            "trend_analysis": "지난 주 대비 상승세, 시장 심리 개선 중",
            "interpretation": {
                "range_explanation": "0-24: 극도의 공포, 25-44: 공포, 45-55: 중립, 56-75: 탐욕, 76-100: 극도의 탐욕",
                "current_meaning": "현재 지수 45는 시장 참가자들이 다소 두려워하고 있음을 의미합니다"
            }
        }
        
        실패시 - {
            "error": "공포&탐욕 지수를 가져올 수 없습니다",
            "details": "Alternative.me API가 응답하지 않습니다",
            "timestamp": "2025-09-26T10:30:00Z",
            "suggestion": "잠시 후 다시 시도해보세요"
        }
    """
    try:
        # 공포&탐욕 지수 데이터 조회
        fng_data = get_fear_greed_data()
        
        # 현재 지수 파싱
        current_fng = fng_data["current"]["data"][0]
        current_value = int(current_fng["value"])
        current_classification, current_description = classify_fear_greed(current_value)
        
        # 과거 데이터 파싱
        history_data = fng_data["history"]["data"]
        
        # 어제 데이터
        yesterday_value = int(history_data[1]["value"]) if len(history_data) > 1 else current_value
        yesterday_classification, _ = classify_fear_greed(yesterday_value)
        
        # 지난 주 데이터 (7일 전)
        last_week_value = int(history_data[7]["value"]) if len(history_data) > 7 else current_value
        last_week_classification, _ = classify_fear_greed(last_week_value)
        
        # 지난 달 데이터 (30일 전)
        last_month_value = int(history_data[-1]["value"]) if len(history_data) > 0 else current_value
        last_month_classification, _ = classify_fear_greed(last_month_value)
        
        # 트렌드 분석
        if current_value > last_week_value:
            trend_analysis = f"지난 주 대비 상승세 ({last_week_value} → {current_value}), 시장 심리 개선 중"
        elif current_value < last_week_value:
            trend_analysis = f"지난 주 대비 하락세 ({last_week_value} → {current_value}), 시장 심리 악화 중"
        else:
            trend_analysis = f"지난 주와 동일한 수준 ({current_value}), 시장 심리 안정"
        
        # 현재 의미 해석
        current_meaning = f"현재 지수 {current_value}는 시장 참가자들이 "
        if current_value <= 24:
            current_meaning += "극도로 두려워하고 있음을 의미합니다"
        elif current_value <= 44:
            current_meaning += "다소 두려워하고 있음을 의미합니다"
        elif current_value <= 55:
            current_meaning += "균형을 유지하고 있음을 의미합니다"
        elif current_value <= 75:
            current_meaning += "탐욕스러워하고 있음을 의미합니다"
        else:
            current_meaning += "극도로 탐욕스러워하고 있음을 의미합니다"
        
        # 결과 반환
        result = {
            "title": "암호화폐 공포&탐욕 지수",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "current": {
                "value": current_value,
                "classification": current_classification,
                "description": current_description
            },
            "history": {
                "yesterday": {"value": yesterday_value, "classification": yesterday_classification},
                "last_week": {"value": last_week_value, "classification": last_week_classification},
                "last_month": {"value": last_month_value, "classification": last_month_classification}
            },
            "trend_analysis": trend_analysis,
            "interpretation": {
                "range_explanation": "0-24: 극도의 공포, 25-44: 공포, 45-55: 중립, 56-75: 탐욕, 76-100: 극도의 탐욕",
                "current_meaning": current_meaning
            }
        }
        
        return result
        
    except requests.RequestException as e:
        # API 연결 오류
        return {
            "error": "공포&탐욕 지수를 가져올 수 없습니다",
            "details": str(e),
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "suggestion": "잠시 후 다시 시도해보세요"
        }
        
    except Exception as e:
        # 기타 예상치 못한 오류
        return {
            "error": "시스템 오류",
            "message": f"예상치 못한 오류가 발생했습니다: {str(e)}",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }

@mcp.tool
def get_coin_dominance() -> Dict[str, Any]:
    """비트코인과 이더리움의 시장 도미넌스를 계산합니다.
    
    Returns:
        dict: 성공시 - {
            "title": "암호화폐 시장 도미넌스",
            "timestamp": "2025-09-26T10:30:00Z",
            "market_cap_info": {
                "total_market_cap_usd": 3500000000000,  # 3.5조 달러
                "data_source": "바이낸스 24시간 거래량 기반 추정"
            },
            "dominance": {
                "bitcoin": {
                    "percentage": 58.5,
                    "market_cap_usd": 2047500000000,
                    "price_usd": 109577.87,
                    "status": "지배적"
                },
                "ethereum": {
                    "percentage": 12.8,
                    "market_cap_usd": 448000000000,
                    "price_usd": 3951.68,
                    "status": "강세"
                },
                "others": {
                    "percentage": 28.7,
                    "market_cap_usd": 1004500000000,
                    "description": "기타 알트코인들"
                }
            },
            "analysis": {
                "btc_dominance_level": "높음",  # 높음(>50%), 보통(30-50%), 낮음(<30%)
                "market_phase": "비트코인 강세장",  # 비트코인 강세장, 알트코인 시즌, 균형
                "interpretation": "비트코인 도미넌스가 58.5%로 높아 비트코인 중심의 시장 상황입니다"
            }
        }
        
        실패시 - {
            "error": "도미넌스 데이터를 계산할 수 없습니다",
            "details": "시가총액 정보를 가져오지 못했습니다",
            "timestamp": "2025-09-26T10:30:00Z"
        }
    """
    try:
        # CoinGecko 글로벌 데이터 조회
        global_data = get_coingecko_global_data()
        
        # 글로벌 데이터에서 도미넌스 정보 추출
        global_stats = global_data.get("data", {})
        market_cap_percentage = global_stats.get("market_cap_percentage", {})
        
        # BTC, ETH 도미넌스 추출
        btc_dominance = market_cap_percentage.get("btc", 0)
        eth_dominance = market_cap_percentage.get("eth", 0)
        others_dominance = 100 - btc_dominance - eth_dominance
        
        # 시가총액 정보
        total_market_cap = global_stats.get("total_market_cap", {}).get("usd", 0)
        btc_market_cap = total_market_cap * (btc_dominance / 100)
        eth_market_cap = total_market_cap * (eth_dominance / 100)
        others_market_cap = total_market_cap * (others_dominance / 100)
        
        # BTC, ETH 가격 조회
        btc_price_data = get_coingecko_price("BTC")
        eth_price_data = get_coingecko_price("ETH")
        
        btc_price = btc_price_data.get("price_usd", 0)
        eth_price = eth_price_data.get("price_usd", 0)
        
        # BTC 도미넌스 레벨 분석
        btc_dominance_level = "높음" if btc_dominance > 50 else "보통" if btc_dominance > 30 else "낮음"
        
        # 시장 단계 분석
        market_phase, phase_description = analyze_market_phase(btc_dominance)
        
        # 해석 생성
        interpretation = f"비트코인 도미넌스가 {btc_dominance:.1f}%로 "
        if btc_dominance > 50:
            interpretation += "높아 비트코인 중심의 시장 상황입니다"
        elif btc_dominance < 35:
            interpretation += "낮아 알트코인들이 활발한 시장 상황입니다"
        else:
            interpretation += "적당해 비트코인과 알트코인이 균형을 이루고 있습니다"
        
        # 결과 반환
        result = {
            "title": "암호화폐 시장 도미넌스",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "market_cap_info": {
                "total_market_cap_usd": int(total_market_cap),
                "data_source": "CoinGecko 글로벌 데이터"
            },
            "dominance": {
                "bitcoin": {
                    "percentage": round(btc_dominance, 1),
                    "market_cap_usd": int(btc_market_cap),
                    "price_usd": btc_price,
                    "status": "지배적" if btc_dominance > 50 else "강세"
                },
                "ethereum": {
                    "percentage": round(eth_dominance, 1),
                    "market_cap_usd": int(eth_market_cap),
                    "price_usd": eth_price,
                    "status": "강세" if eth_dominance > 15 else "보통"
                },
                "others": {
                    "percentage": round(others_dominance, 1),
                    "market_cap_usd": int(others_market_cap),
                    "description": "기타 알트코인들"
                }
            },
            "analysis": {
                "btc_dominance_level": btc_dominance_level,
                "market_phase": market_phase,
                "interpretation": interpretation
            }
        }
        
        return result
        
    except requests.RequestException as e:
        # API 연결 오류
        return {
            "error": "도미넌스 데이터를 계산할 수 없습니다",
            "details": str(e),
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
    except Exception as e:
        # 기타 예상치 못한 오류
        return {
            "error": "시스템 오류",
            "message": f"예상치 못한 오류가 발생했습니다: {str(e)}",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }

@mcp.tool
def get_kimchi_premium_simple(symbol: str = "BTC") -> Dict[str, Any]:
    """단순화된 김치 프리미엄 계산 (테스트용)
    
    Args:
        symbol: 코인 심볼 (현재 BTC만 지원)
    
    Returns:
        dict: 김치 프리미엄 계산 결과
    """
    try:
        if symbol != "BTC":
            return {"error": "현재 BTC만 지원합니다"}
        
        print(f"Debug: 단순화된 김치 프리미엄 계산 시작 - {symbol}")
        
        # 환율 조회 (간단한 방법)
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
        
        return {
            "symbol": "BTC",
            "upbit_krw": btc_krw,
            "coingecko_usd": btc_usd,
            "exchange_rate": rate,
            "premium_percent": round(premium, 2),
            "status": "프리미엄" if premium > 0.5 else "디스카운트" if premium < -0.5 else "균형",
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
    except Exception as e:
        print(f"Debug: 예상치 못한 오류: {e}")
        return {"error": f"계산 실패: {str(e)}"}

# 서버 실행
if __name__ == "__main__":
    mcp.run()
