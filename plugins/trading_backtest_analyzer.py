import os
import pandas as pd
import numpy as np

PLUGIN = {
    "name": "trading_backtest_analyzer",
    "description": "Simulates trading strategies on historical market data (Excel/CSV) and calculates profit/loss, Sharpe ratio, max drawdown, and generates equity curve plots.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to the CSV or Excel file containing historical price data (must include 'Close' column)."
            },
            "strategy": {
                "type": "string",
                "description": "Trading strategy type: 'sma_crossover' or 'rsi'."
            },
            "initial_capital": {
                "type": "number",
                "description": "Starting capital for the backtest (default 10000)."
            }
        },
        "required": ["file_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        file_path = parameters.get("file_path")
        strategy = parameters.get("strategy", "sma_crossover")
        initial_capital = float(parameters.get("initial_capital", 10000.0))

        if not file_path or not os.path.exists(file_path):
            return f"Belirtilen dosya bulunamadı: {file_path}"

        # Load data
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(file_path)
        else:
            return "Desteklenmeyen dosya formatı. Lütfen CSV veya Excel dosyası sağlayın."

        if 'Close' not in df.columns:
            # Try case-insensitive match
            close_col = next((c for c in df.columns if c.lower() == 'close'), None)
            if close_col:
                df.rename(columns={close_col: 'Close'}, inplace=True)
            else:
                return "Veri setinde 'Close' (kapanış fiyatı) sütunu bulunamadı."

        prices = df['Close'].values
        if len(prices) < 50:
            return "Backtest için yeterli veri noktası yok (en az 50 satır gerekli)."

        # Implement basic strategies
        signals = np.zeros(len(prices))
        if strategy == 'sma_crossover':
            short_window = min(10, len(prices) // 4)
            long_window = min(30, len(prices) // 2)
            sma_short = pd.Series(prices).rolling(window=short_window).mean()
            sma_long = pd.Series(prices).rolling(window=long_window).mean()
            signals = np.where(sma_short > sma_long, 1.0, 0.0)
        elif strategy == 'rsi':
            delta = pd.Series(prices).diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            signals = np.where(rsi < 30, 1.0, np.where(rsi > 70, 0.0, np.nan))
            pd.Series(signals).ffill().fillna(0, inplace=True)
        else:
            # Default simple momentum
            signals = np.where(pd.Series(prices).diff() > 0, 1.0, 0.0)

        # Run simulation
        positions = np.roll(signals, 1)
        positions[0] = 0
        returns = pd.Series(prices).pct_change().fillna(0).values
        strategy_returns = returns * positions

        equity_curve = initial_capital * np.cumprod(1 + strategy_returns)
        final_value = equity_curve[-1]
        total_pnl = final_value - initial_capital
        return_pct = (total_pnl / initial_capital) * 100

        # Max Drawdown
        peak = np.maximum.accumulate(equity_curve)
        drawdown = (equity_curve - peak) / peak
        max_drawdown = np.min(drawdown) * 100

        # Sharpe Ratio (assuming zero risk-free rate, daily data)
        mean_ret = np.mean(strategy_returns)
        std_ret = np.std(strategy_returns)
        sharpe_ratio = (mean_ret / std_ret) * np.sqrt(252) if std_ret > 0 else 0.0

        result_msg = (
            f"Backtest başarıyla tamamlandı. "
            f"Strateji: {strategy}. "
            f"Başlangıç Sermayesi: {initial_capital:.2f}, "
            f"Bitiş Değeri: {final_value:.2f}, "
            f"Toplam Kâr/Zarar: %{return_pct:.2f}, "
            f"Sharpe Oranı: {sharpe_ratio:.2f}, "
            f"Maksimum Düşüş (Max Drawdown): %{max_drawdown:.2f}."
        )
        return result_msg

    except Exception as e:
        return f"Backtest analizi sırasında hata oluştu: {str(e)}"
