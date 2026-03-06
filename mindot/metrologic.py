"""
Metrologic Integration for MindOT
Uses pandas_ta for technical analysis indicators
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
from datetime import datetime


@dataclass
class TechnicalIndicators:
    """Container for technical indicator values"""
    sma: Optional[float] = None
    ema: Optional[float] = None
    rsi: Optional[float] = None
    macd: Optional[Dict[str, float]] = None
    bollinger: Optional[Dict[str, float]] = None
    atr: Optional[float] = None
    adx: Optional[float] = None


@dataclass
class TrendSignal:
    """Container for trend analysis signals"""
    direction: str  # 'uptrend', 'downtrend', 'sideways'
    strength: float  # 0.0 to 1.0
    signals: List[str]
    indicators: TechnicalIndicators


class MetrologicModel:
    """
    Metrologic Model for time-series analysis and technical indicators.
    Uses pandas_ta for calculations.
    """
    
    def __init__(self, data: Optional[pd.DataFrame] = None):
        """
        Initialize Metrologic model.
        
        Args:
            data: Optional DataFrame with OHLCV data
        """
        self.data = data
        self._indicators: Optional[TechnicalIndicators] = None
    
    def set_data(self, data: pd.DataFrame) -> 'MetrologicModel':
        """
        Set price data.
        
        Args:
            data: DataFrame with at least 'close' column, optionally OHLC
            
        Returns:
            Self for chaining
        """
        self.data = data
        return self
    
    def calculate_indicators(
        self, 
        close: Optional[pd.Series] = None,
        high: Optional[pd.Series] = None,
        low: Optional[pd.Series] = None,
        volume: Optional[pd.Series] = None
    ) -> TechnicalIndicators:
        """
        Calculate technical indicators.
        
        Args:
            close: Close prices (uses data['close'] if not provided)
            high: High prices
            low: Low prices
            volume: Volume
            
        Returns:
            TechnicalIndicators with calculated values
        """
        if close is None:
            if self.data is None or 'close' not in self.data:
                raise ValueError("No close data available")
            close = self.data['close']
        
        if high is None and self.data is not None and 'high' in self.data:
            high = self.data['high']
        if low is None and self.data is not None and 'low' in self.data:
            low = self.data['low']
        if volume is None and self.data is not None and 'volume' in self.data:
            volume = self.data['volume']
        
        # Calculate indicators using pandas_ta
        indicators = TechnicalIndicators()
        
        # SMA & EMA
        try:
            indicators.sma = float(ta.sma(close, length=20).iloc[-1])
            indicators.ema = float(ta.ema(close, length=20).iloc[-1])
        except Exception:
            pass
        
        # RSI
        try:
            indicators.rsi = float(ta.rsi(close, length=14).iloc[-1])
        except Exception:
            pass
        
        # MACD
        try:
            macd = ta.macd(close)
            if macd is not None and not macd.empty:
                indicators.macd = {
                    'macd': float(macd.iloc[-1]['MACD_12_26_9']),
                    'signal': float(macd.iloc[-1]['MACDh_12_26_9']),
                    'histogram': float(macd.iloc[-1]['MACDs_12_26_9'])
                }
        except Exception:
            pass
        
        # Bollinger Bands
        try:
            bbands = ta.bbands(close, length=20, std=2)
            if bbands is not None and not bbands.empty:
                indicators.bollinger = {
                    'upper': float(bbands.iloc[-1]['BBU_20_2.0']),
                    'middle': float(bbands.iloc[-1]['BBM_20_2.0']),
                    'lower': float(bbands.iloc[-1]['BBL_20_2.0']),
                    'width': float(bbands.iloc[-1]['BBW_20_2.0']),
                    'percent': float(bbands.iloc[-1]['BBP_20_2.0'])
                }
        except Exception:
            pass
        
        # ATR (Average True Range)
        if high is not None and low is not None:
            try:
                indicators.atr = float(ta.atr(high, low, close, length=14).iloc[-1])
            except Exception:
                pass
        
        # ADX (Average Directional Index)
        if high is not None and low is not None:
            try:
                indicators.adx = float(ta.adx(high, low, close, length=14).iloc[-1])
            except Exception:
                pass
        
        self._indicators = indicators
        return indicators
    
    def analyze_trend(self) -> TrendSignal:
        """
        Analyze current trend based on indicators.
        
        Returns:
            TrendSignal with direction, strength, and signals
        """
        if self._indicators is None:
            self.calculate_indicators()
        
        indicators = self._indicators
        signals = []
        
        # Determine direction
        direction = 'sideways'
        if indicators.sma is not None and indicators.ema is not None:
            if indicators.ema > indicators.sma:
                direction = 'uptrend'
                signals.append('EMA above SMA - bullish')
            elif indicators.ema < indicators.sma:
                direction = 'downtrend'
                signals.append('EMA below SMA - bearish')
        
        # RSI signals
        if indicators.rsi is not None:
            if indicators.rsi > 70:
                signals.append(f'RSI overbought ({indicators.rsi:.1f})')
            elif indicators.rsi < 30:
                signals.append(f'RSI oversold ({indicators.rsi:.1f})')
        
        # MACD signals
        if indicators.macd is not None:
            if indicators.macd['histogram'] > 0:
                signals.append('MACD histogram positive - bullish momentum')
            else:
                signals.append('MACD histogram negative - bearish momentum')
        
        # Bollinger signals
        if indicators.bollinger is not None and indicators.sma is not None:
            if close_prices := (self.data['close'] if self.data is not None else None):
                if len(close_prices) > 0:
                    current_close = float(close_prices.iloc[-1])
                    bb = indicators.bollinger
                    if current_close > bb['upper']:
                        signals.append('Price above upper Bollinger Band')
                    elif current_close < bb['lower']:
                        signals.append('Price below lower Bollinger Band')
        
        # Calculate strength
        strength = 0.5
        signal_count = len(signals)
        if signal_count >= 3:
            strength = 0.9
        elif signal_count == 2:
            strength = 0.7
        elif signal_count == 1:
            strength = 0.5
        
        # Adjust based on ADX
        if indicators.adx is not None:
            if indicators.adx > 25:
                strength = min(1.0, strength + 0.2)
            elif indicators.adx < 20:
                strength = max(0.0, strength - 0.2)
        
        return TrendSignal(
            direction=direction,
            strength=strength,
            signals=signals,
            indicators=indicators
        )


class MetrologicMethod:
    """
    MetrologicMethod for MindOT - time-series based decision support.
    """
    
    def __init__(self):
        self.model = MetrologicModel()
        self._price_history: List[float] = []
    
    def add_price(self, price: float) -> None:
        """Add a price observation"""
        self._price_history.append(price)
    
    def add_prices(self, prices: List[float]) -> None:
        """Add multiple price observations"""
        self._price_history.extend(prices)
    
    def analyze_current(self) -> TrendSignal:
        """
        Analyze current market state.
        
        Returns:
            TrendSignal with analysis
        """
        if len(self._price_history) < 20:
            return TrendSignal(
                direction='insufficient_data',
                strength=0.0,
                signals=['Need at least 20 price points'],
                indicators=TechnicalIndicators()
            )
        
        df = pd.DataFrame({'close': self._price_history})
        self.model.set_data(df)
        return self.model.analyze_trend()
    
    def generate_signals(self) -> Dict[str, str]:
        """
        Generate BUY/SELL/HOLD signals.
        
        Returns:
            Dictionary with signal recommendations
        """
        trend = self.analyze_current()
        
        signals = {}
        
        # RSI-based
        if trend.indicators.rsi is not None:
            if trend.indicators.rsi < 30:
                signals['rsi'] = 'BUY (oversold)'
            elif trend.indicators.rsi > 70:
                signals['rsi'] = 'SELL (overbought)'
            else:
                signals['rsi'] = 'HOLD'
        
        # MACD-based
        if trend.indicators.macd is not None:
            if trend.indicators.macd['histogram'] > 0:
                signals['macd'] = 'BUY (positive momentum)'
            else:
                signals['macd'] = 'SELL (negative momentum)'
        
        # Trend-based
        signals['trend'] = f"{trend.direction.upper()} (strength: {trend.strength:.0%})"
        
        return signals


class StatisticalAnalyzer:
    """
    Statistical analysis for decision support.
    """
    
    @staticmethod
    def analyze(data: Union[List[float], np.ndarray]) -> Dict[str, float]:
        """
        Perform statistical analysis on data.
        
        Args:
            data: Numeric data
            
        Returns:
            Dictionary with statistical measures
        """
        arr = np.array(data)
        
        return {
            'mean': float(np.mean(arr)),
            'median': float(np.median(arr)),
            'std': float(np.std(arr)),
            'min': float(np.min(arr)),
            'max': float(np.max(arr)),
            'range': float(np.max(arr) - np.min(arr)),
            'cv': float(np.std(arr) / np.mean(arr)) if np.mean(arr) != 0 else 0.0,
            'q25': float(np.percentile(arr, 25)),
            'q75': float(np.percentile(arr, 75)),
            'iqr': float(np.percentile(arr, 75) - np.percentile(arr, 25)),
            'skew': float(pd.Series(arr).skew()) if len(arr) > 2 else 0.0,
            'kurtosis': float(pd.Series(arr).kurtosis()) if len(arr) > 3 else 0.0
        }
    
    @staticmethod
    def compare_distributions(
        data1: Union[List[float], np.ndarray],
        data2: Union[List[float], np.ndarray]
    ) -> Dict[str, Any]:
        """
        Compare two distributions.
        
        Args:
            data1: First dataset
            data2: Second dataset
            
        Returns:
            Comparison metrics
        """
        arr1 = np.array(data1)
        arr2 = np.array(data2)
        
        return {
            'mean_diff': float(np.mean(arr1) - np.mean(arr2)),
            'std_ratio': float(np.std(arr1) / np.std(arr2)) if np.std(arr2) != 0 else 0.0,
            'overlap_coefficient': StatisticalAnalyzer._overlap_coefficient(arr1, arr2)
        }
    
    @staticmethod
    def _overlap_coefficient(a: np.ndarray, b: np.ndarray) -> float:
        """Calculate overlap coefficient between two distributions"""
        min_val = max(a.min(), b.min())
        max_val = min(a.max(), b.max())
        
        if max_val <= min_val:
            return 0.0
        
        overlap = max_val - min_val
        return float(overlap / min(a.max() - a.min(), b.max() - b.min()))


# Import pandas_ta as 'ta' for convenience
import pandas_ta as ta
