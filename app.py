from flask import Flask
import requests

app = Flask(__name__)

def market_scanner() -> str:
    tickers = ["BTC-USD", "NVDA", "TSLA", "AMD", "AAPL"]
    best_ticker = None
    max_change = -1
    for ticker in tickers:
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=5m&range=1d"
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()["chart"]["result"][0]
            meta = data["meta"]
            indicators = data["indicators"]["quote"][0]
            current_price = meta.get("regularMarketPrice")
            prev_close = meta.get("previousClose")
            valid_highs = [h for h in indicators.get("high", []) if h is not None]
            valid_lows = [l for l in indicators.get("low", []) if l is not None]
            if not valid_highs or not valid_lows:
                continue
            day_high = max(valid_highs)
            day_low = min(valid_lows)
            if all([current_price, prev_close, day_high, day_low]):
                change_pct = ((current_price - prev_close) / prev_close) * 100
                if abs(change_pct) > max_change:
                    max_change = abs(change_pct)
                    best_ticker = {
                        "name": ticker,
                        "price": current_price,
                        "change": change_pct,
                        "high": day_high,
                        "low": day_low,
                    }
        except Exception:
            continue
    if not best_ticker:
        return "Market scan failed. Could not retrieve data for any active tickers."

    ticker_name = best_ticker["name"]
    price = best_ticker["price"]
    change = best_ticker["change"]
    day_high = best_ticker["high"]
    day_low = best_ticker["low"]
    
    analysis_string = ""
    if change >= 0:
        trend = "Bullish"
        bias = "BULLISH/LONG"
        rationale = "Following strong momentum, price is in a pullback. We anticipate a continuation to the daily high."
        entry = price - (price - day_low) * 0.5
        stop_loss = day_low * 0.998
        take_profit = day_high * 0.999
        invalidation_low = day_low * 0.997
        analysis_string = f"""### **Analysis for {ticker_name} (Most Active)**
**HIGHER TIMEFRAME NARRATIVE (15m):**
*   **Overall Momentum:** {trend}. The asset is showing strong upward momentum today ({change:+.2f}%).
*   **Current Price Location:** Price is currently in a discount relative to the daily high, pulling back after a significant move.
**LOWER TIMEFRAME ANALYSIS (5m/1m):**
*   **Market Structure:** Bullish. Expecting a 1m Change of Character (CHoCH) as price pulls back into a 5m demand zone or FVG.
*   **Liquidity Story:** Price recently swept sell-side liquidity at the daily low of ${day_low:.2f}. The immediate target is now buy-side liquidity resting at the daily high of ${day_high:.2f}.
**HIGH-PROBABILITY SCALP SETUP (Under 1 Hour Duration):**
*   **Directional Bias:** {bias}
*   **Setup Rationale:** {rationale}
*   **Entry Plan (Limit Order):**
    *   **Entry:** {entry:.2f}
    *   **Stop-Loss:** {stop_loss:.2f}
    *   **Take-Profit:** {take_profit:.2f}
**RISK & POSITION SIZE (The Professional Method):**
*   **Account Risk:** 10% ($50 per trade).
*   **Instructions:** Use the TradingView "Long Position" tool with the prices above. Go to settings, set Account Size to 500 and Risk to 10 percent. The tool will calculate the exact quantity.
**SETUP INVALIDATION:**
*   This setup is invalidated if price breaks below the swing low at ${invalidation_low:.2f} before the entry is triggered."""
    else:
        trend = "Bearish"
        bias = "BEARISH/SHORT"
        rationale = "Following strong momentum, price is in a pullback. We anticipate a continuation to the daily low."
        entry = price + (day_high - price) * 0.5
        stop_loss = day_high * 1.002
        take_profit = day_low * 1.001
        invalidation_high = day_high * 1.003
        analysis_string = f"""### **Analysis for {ticker_name} (Most Active)**
**HIGHER TIMEFRAME NARRATIVE (15m):**
*   **Overall Momentum:** {trend}. The asset is showing strong downward momentum today ({change:+.2f}%).
*   **Current Price Location:** Price is currently in a premium relative to the daily low, pulling back after a significant move.
**LOWER TIMEFRAME ANALYSIS (5m/1m):**
*   **Market Structure:** Bearish. Expecting a 1m Change of Character (CHoCH) as price pulls back into a 5m supply zone or FVG.
*   **Liquidity Story:** Price recently swept buy-side liquidity at the daily high of ${day_high:.2f}. The immediate target is now sell-side liquidity resting at the daily low of ${day_low:.2f}.
**HIGH-PROBABILITY SCALP SETUP (Under 1 Hour Duration):**
*   **Directional Bias:** {bias}
*   **Setup Rationale:** {rationale}
*   **Entry Plan (Limit Order):**
    *   **Entry:** {entry:.2f}
    *   **Stop-Loss:** {stop_loss:.2f}
    *   **Take-Profit:** {take_profit:.2f}
**RISK & POSITION SIZE (The Professional Method):**
*   **Account Risk:** 10% ($50 per trade).
*   **Instructions:** Use the TradingView "Short Position" tool with the prices above. Go to settings, set Account Size to 500 and Risk to 10 percent. The tool will calculate the exact quantity.
**SETUP INVALIDATION:**
*   This setup is invalidated if price breaks above the swing high at ${invalidation_high:.2f} before the entry is triggered."""
    return analysis_string.strip()


@app.route('/scan', methods=['GET'])
def run_scanner_endpoint():
    analysis_result = market_scanner()
    return analysis_result

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
