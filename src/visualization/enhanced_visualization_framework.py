# Enhanced Visualization Framework
# Comprehensive visualization system with interactive charts, advanced analytics, and real-time monitoring

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
import plotly.subplots as sp
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union, Tuple, Callable
import logging
import time
import threading
from datetime import datetime, timedelta
from enum import Enum
import json
import pickle
from pathlib import Path
import warnings
import asyncio
from concurrent.futures import ThreadPoolExecutor
import queue
from collections import defaultdict, deque
import base64
import io
from PIL import Image
import cv2
import networkx as nx
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans
import umap

# Import enhanced logging system
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance, LogLevel, AlertType, Alert

# Import enhanced components
from ..strategies.enhanced_strategy_framework import EnhancedStrategyBase, StrategyConfig, StrategyMetrics, TradingSignal
from ..backtesting.enhanced_backtesting_framework import EnhancedBacktestEngine, BacktestConfig, BacktestResult
from ..infrastructure.enhanced_exchange_integration import BaseExchange, ExchangeConfig, ExchangeManager

warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class ChartType(Enum):
    """Chart types"""
    LINE = "LINE"
    CANDLESTICK = "CANDLESTICK"
    BAR = "BAR"
    SCATTER = "SCATTER"
    HEATMAP = "HEATMAP"
    HISTOGRAM = "HISTOGRAM"
    BOX = "BOX"
    VIOLIN = "VIOLIN"
    PIE = "PIE"
    DONUT = "DONUT"
    TREEMAP = "TREEMAP"
    SUNBURST = "SUNBURST"
    SANKEY = "SANKEY"
    PARALLEL_COORDINATES = "PARALLEL_COORDINATES"
    RADAR = "RADAR"
    POLAR = "POLAR"
    CONTOUR = "CONTOUR"
    SURFACE = "SURFACE"
    VOLUME = "VOLUME"
    MACD = "MACD"
    RSI = "RSI"
    BOLLINGER_BANDS = "BOLLINGER_BANDS"
    FIBONACCI = "FIBONACCI"
    SUPPORT_RESISTANCE = "SUPPORT_RESISTANCE"

class VisualizationMode(Enum):
    """Visualization modes"""
    STATIC = "STATIC"
    INTERACTIVE = "INTERACTIVE"
    ANIMATED = "ANIMATED"
    REAL_TIME = "REAL_TIME"

@dataclass
class VisualizationConfig:
    """Visualization configuration"""
    # Basic settings
    chart_type: ChartType
    mode: VisualizationMode = VisualizationMode.INTERACTIVE
    width: int = 1200
    height: int = 800
    title: str = ""
    x_label: str = ""
    y_label: str = ""
    
    # Styling
    theme: str = "plotly_white"
    color_scheme: str = "viridis"
    font_size: int = 12
    line_width: int = 2
    marker_size: int = 6
    
    # Layout
    show_legend: bool = True
    show_grid: bool = True
    show_axes: bool = True
    show_title: bool = True
    
    # Interactive features
    enable_zoom: bool = True
    enable_pan: bool = True
    enable_hover: bool = True
    enable_selection: bool = False
    enable_brush: bool = False
    
    # Animation
    enable_animation: bool = False
    animation_duration: float = 1.0
    animation_frames: int = 100
    
    # Real-time
    enable_real_time: bool = False
    update_interval: float = 1.0
    max_data_points: int = 1000
    
    # Export
    enable_export: bool = True
    export_formats: List[str] = field(default_factory=lambda: ["png", "html", "pdf"])
    export_directory: str = "visualizations"
    
    # Performance
    enable_caching: bool = True
    cache_size: int = 100
    enable_compression: bool = True
    
    def validate(self) -> bool:
        """Validate visualization configuration"""
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Width and height must be positive")
        
        if self.font_size <= 0:
            raise ValueError("Font size must be positive")
        
        if self.update_interval <= 0:
            raise ValueError("Update interval must be positive")
        
        return True

@dataclass
class ChartData:
    """Chart data representation"""
    x: Union[List, np.ndarray, pd.Series]
    y: Union[List, np.ndarray, pd.Series]
    z: Optional[Union[List, np.ndarray, pd.Series]] = None
    labels: Optional[Union[List, np.ndarray, pd.Series]] = None
    colors: Optional[Union[List, np.ndarray, pd.Series]] = None
    sizes: Optional[Union[List, np.ndarray, pd.Series]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

class BaseVisualizer(ABC):
    """Base visualizer class"""
    
    def __init__(self, config: VisualizationConfig):
        self.config = config
        self.config.validate()
        
        # Initialize logging
        self.logger = get_logger(f"Visualizer_{self.config.chart_type.value}")
        
        # Data management
        self.data = {}
        self.cache = {}
        
        # Real-time data
        self.real_time_data = deque(maxlen=self.config.max_data_points)
        self.real_time_active = False
        
        # Animation
        self.animation_frames = []
        self.animation_active = False
        
        # Export
        self.export_directory = Path(self.config.export_directory)
        self.export_directory.mkdir(exist_ok=True)
        
        # Performance
        self.performance_metrics = {}
        
        self.logger.info(f"Visualizer initialized for {self.config.chart_type.value}")
    
    @abstractmethod
    def create_chart(self, data: ChartData) -> Any:
        """Create chart from data"""
        pass
    
    @abstractmethod
    def update_chart(self, chart: Any, data: ChartData) -> Any:
        """Update existing chart with new data"""
        pass
    
    def add_data(self, name: str, data: ChartData):
        """Add data to visualizer"""
        try:
            self.data[name] = data
            
            # Cache data if enabled
            if self.config.enable_caching:
                self.cache[name] = data
            
            self.logger.info(f"Data {name} added to visualizer")
            
        except Exception as e:
            self.logger.error(f"Error adding data: {e}")
    
    def remove_data(self, name: str):
        """Remove data from visualizer"""
        try:
            if name in self.data:
                del self.data[name]
            
            if name in self.cache:
                del self.cache[name]
            
            self.logger.info(f"Data {name} removed from visualizer")
            
        except Exception as e:
            self.logger.error(f"Error removing data: {e}")
    
    def start_real_time(self):
        """Start real-time data updates"""
        if self.real_time_active:
            return
        
        self.real_time_active = True
        self.logger.info("Real-time updates started")
    
    def stop_real_time(self):
        """Stop real-time data updates"""
        self.real_time_active = False
        self.logger.info("Real-time updates stopped")
    
    def start_animation(self):
        """Start animation"""
        if self.animation_active:
            return
        
        self.animation_active = True
        self.logger.info("Animation started")
    
    def stop_animation(self):
        """Stop animation"""
        self.animation_active = False
        self.logger.info("Animation stopped")
    
    def export_chart(self, chart: Any, filename: str, format: str = "png") -> str:
        """Export chart to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{filename}_{timestamp}.{format}"
            filepath = self.export_directory / filename
            
            if format == "png":
                chart.write_image(str(filepath))
            elif format == "html":
                chart.write_html(str(filepath))
            elif format == "pdf":
                chart.write_image(str(filepath), format="pdf")
            elif format == "svg":
                chart.write_image(str(filepath), format="svg")
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            self.logger.info(f"Chart exported to {filepath}")
            return str(filepath)
            
        except Exception as e:
            self.logger.error(f"Error exporting chart: {e}")
            return ""
    
    def get_performance_metrics(self) -> Dict[str, float]:
        """Get performance metrics"""
        return self.performance_metrics.copy()

class PlotlyVisualizer(BaseVisualizer):
    """Plotly-based visualizer with interactive features"""
    
    def __init__(self, config: VisualizationConfig):
        super().__init__(config)
        
        # Set theme
        if self.config.theme == "plotly_white":
            self.theme = "plotly_white"
        elif self.config.theme == "plotly_dark":
            self.theme = "plotly_dark"
        else:
            self.theme = "plotly_white"
    
    def create_chart(self, data: ChartData) -> go.Figure:
        """Create Plotly chart from data"""
        try:
            if self.config.chart_type == ChartType.LINE:
                return self._create_line_chart(data)
            elif self.config.chart_type == ChartType.CANDLESTICK:
                return self._create_candlestick_chart(data)
            elif self.config.chart_type == ChartType.BAR:
                return self._create_bar_chart(data)
            elif self.config.chart_type == ChartType.SCATTER:
                return self._create_scatter_chart(data)
            elif self.config.chart_type == ChartType.HEATMAP:
                return self._create_heatmap_chart(data)
            elif self.config.chart_type == ChartType.HISTOGRAM:
                return self._create_histogram_chart(data)
            elif self.config.chart_type == ChartType.BOX:
                return self._create_box_chart(data)
            elif self.config.chart_type == ChartType.VIOLIN:
                return self._create_violin_chart(data)
            elif self.config.chart_type == ChartType.PIE:
                return self._create_pie_chart(data)
            elif self.config.chart_type == ChartType.DONUT:
                return self._create_donut_chart(data)
            elif self.config.chart_type == ChartType.TREEMAP:
                return self._create_treemap_chart(data)
            elif self.config.chart_type == ChartType.SUNBURST:
                return self._create_sunburst_chart(data)
            elif self.config.chart_type == ChartType.SANKEY:
                return self._create_sankey_chart(data)
            elif self.config.chart_type == ChartType.PARALLEL_COORDINATES:
                return self._create_parallel_coordinates_chart(data)
            elif self.config.chart_type == ChartType.RADAR:
                return self._create_radar_chart(data)
            elif self.config.chart_type == ChartType.POLAR:
                return self._create_polar_chart(data)
            elif self.config.chart_type == ChartType.CONTOUR:
                return self._create_contour_chart(data)
            elif self.config.chart_type == ChartType.SURFACE:
                return self._create_surface_chart(data)
            elif self.config.chart_type == ChartType.VOLUME:
                return self._create_volume_chart(data)
            elif self.config.chart_type == ChartType.MACD:
                return self._create_macd_chart(data)
            elif self.config.chart_type == ChartType.RSI:
                return self._create_rsi_chart(data)
            elif self.config.chart_type == ChartType.BOLLINGER_BANDS:
                return self._create_bollinger_bands_chart(data)
            elif self.config.chart_type == ChartType.FIBONACCI:
                return self._create_fibonacci_chart(data)
            elif self.config.chart_type == ChartType.SUPPORT_RESISTANCE:
                return self._create_support_resistance_chart(data)
            else:
                raise ValueError(f"Unsupported chart type: {self.config.chart_type}")
                
        except Exception as e:
            self.logger.error(f"Error creating chart: {e}")
            raise
    
    def _create_line_chart(self, data: ChartData) -> go.Figure:
        """Create line chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.y,
            mode='lines',
            name=data.metadata.get('name', 'Line'),
            line=dict(width=self.config.line_width),
            hovertemplate='<b>%{fullData.name}</b><br>' +
                         'X: %{x}<br>' +
                         'Y: %{y}<br>' +
                         '<extra></extra>'
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_candlestick_chart(self, data: ChartData) -> go.Figure:
        """Create candlestick chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Candlestick(
            x=data.x,
            open=data.metadata.get('open'),
            high=data.metadata.get('high'),
            low=data.metadata.get('low'),
            close=data.y,
            name='Candlestick'
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_bar_chart(self, data: ChartData) -> go.Figure:
        """Create bar chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=data.x,
            y=data.y,
            name=data.metadata.get('name', 'Bar'),
            marker_color=data.colors
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_scatter_chart(self, data: ChartData) -> go.Figure:
        """Create scatter chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.y,
            mode='markers',
            name=data.metadata.get('name', 'Scatter'),
            marker=dict(
                size=data.sizes or self.config.marker_size,
                color=data.colors,
                colorscale=self.config.color_scheme
            ),
            hovertemplate='<b>%{fullData.name}</b><br>' +
                         'X: %{x}<br>' +
                         'Y: %{y}<br>' +
                         '<extra></extra>'
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_heatmap_chart(self, data: ChartData) -> go.Figure:
        """Create heatmap chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Heatmap(
            x=data.x,
            y=data.y,
            z=data.z,
            colorscale=self.config.color_scheme,
            hovertemplate='<b>Heatmap</b><br>' +
                         'X: %{x}<br>' +
                         'Y: %{y}<br>' +
                         'Z: %{z}<br>' +
                         '<extra></extra>'
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height
        )
        
        return fig
    
    def _create_histogram_chart(self, data: ChartData) -> go.Figure:
        """Create histogram chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Histogram(
            x=data.y,
            name=data.metadata.get('name', 'Histogram'),
            marker_color=data.colors
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_box_chart(self, data: ChartData) -> go.Figure:
        """Create box chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Box(
            y=data.y,
            name=data.metadata.get('name', 'Box'),
            marker_color=data.colors
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_violin_chart(self, data: ChartData) -> go.Figure:
        """Create violin chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Violin(
            y=data.y,
            name=data.metadata.get('name', 'Violin'),
            marker_color=data.colors
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_pie_chart(self, data: ChartData) -> go.Figure:
        """Create pie chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Pie(
            labels=data.labels,
            values=data.y,
            name=data.metadata.get('name', 'Pie')
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_donut_chart(self, data: ChartData) -> go.Figure:
        """Create donut chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Pie(
            labels=data.labels,
            values=data.y,
            hole=0.4,
            name=data.metadata.get('name', 'Donut')
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_treemap_chart(self, data: ChartData) -> go.Figure:
        """Create treemap chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Treemap(
            labels=data.labels,
            values=data.y,
            parents=data.metadata.get('parents'),
            name=data.metadata.get('name', 'Treemap')
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height
        )
        
        return fig
    
    def _create_sunburst_chart(self, data: ChartData) -> go.Figure:
        """Create sunburst chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Sunburst(
            labels=data.labels,
            values=data.y,
            parents=data.metadata.get('parents'),
            name=data.metadata.get('name', 'Sunburst')
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height
        )
        
        return fig
    
    def _create_sankey_chart(self, data: ChartData) -> go.Figure:
        """Create Sankey chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Sankey(
            node=dict(
                label=data.labels,
                color=data.colors
            ),
            link=dict(
                source=data.metadata.get('source'),
                target=data.metadata.get('target'),
                value=data.y
            )
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height
        )
        
        return fig
    
    def _create_parallel_coordinates_chart(self, data: ChartData) -> go.Figure:
        """Create parallel coordinates chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Parcoords(
            line=dict(color=data.colors),
            dimensions=list(data.metadata.get('dimensions', {}).items())
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height
        )
        
        return fig
    
    def _create_radar_chart(self, data: ChartData) -> go.Figure:
        """Create radar chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=data.y,
            theta=data.labels,
            fill='toself',
            name=data.metadata.get('name', 'Radar')
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_polar_chart(self, data: ChartData) -> go.Figure:
        """Create polar chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=data.y,
            theta=data.x,
            mode='markers',
            name=data.metadata.get('name', 'Polar'),
            marker=dict(
                size=data.sizes or self.config.marker_size,
                color=data.colors
            )
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_contour_chart(self, data: ChartData) -> go.Figure:
        """Create contour chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Contour(
            x=data.x,
            y=data.y,
            z=data.z,
            colorscale=self.config.color_scheme
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height
        )
        
        return fig
    
    def _create_surface_chart(self, data: ChartData) -> go.Figure:
        """Create surface chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Surface(
            x=data.x,
            y=data.y,
            z=data.z,
            colorscale=self.config.color_scheme
        ))
        
        fig.update_layout(
            title=self.config.title,
            xaxis_title=self.config.x_label,
            yaxis_title=self.config.y_label,
            template=self.theme,
            width=self.config.width,
            height=self.config.height
        )
        
        return fig
    
    def _create_volume_chart(self, data: ChartData) -> go.Figure:
        """Create volume chart"""
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=('Price', 'Volume'),
            row_width=[0.7, 0.3]
        )
        
        # Price chart
        fig.add_trace(go.Candlestick(
            x=data.x,
            open=data.metadata.get('open'),
            high=data.metadata.get('high'),
            low=data.metadata.get('low'),
            close=data.y,
            name='Price'
        ), row=1, col=1)
        
        # Volume chart
        fig.add_trace(go.Bar(
            x=data.x,
            y=data.metadata.get('volume'),
            name='Volume',
            marker_color='blue'
        ), row=2, col=1)
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_macd_chart(self, data: ChartData) -> go.Figure:
        """Create MACD chart"""
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=('Price', 'MACD'),
            row_width=[0.7, 0.3]
        )
        
        # Price chart
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.y,
            mode='lines',
            name='Price'
        ), row=1, col=1)
        
        # MACD chart
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.metadata.get('macd'),
            mode='lines',
            name='MACD'
        ), row=2, col=1)
        
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.metadata.get('signal'),
            mode='lines',
            name='Signal'
        ), row=2, col=1)
        
        fig.add_trace(go.Bar(
            x=data.x,
            y=data.metadata.get('histogram'),
            name='Histogram'
        ), row=2, col=1)
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_rsi_chart(self, data: ChartData) -> go.Figure:
        """Create RSI chart"""
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=('Price', 'RSI'),
            row_width=[0.7, 0.3]
        )
        
        # Price chart
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.y,
            mode='lines',
            name='Price'
        ), row=1, col=1)
        
        # RSI chart
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.metadata.get('rsi'),
            mode='lines',
            name='RSI'
        ), row=2, col=1)
        
        # RSI levels
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_bollinger_bands_chart(self, data: ChartData) -> go.Figure:
        """Create Bollinger Bands chart"""
        fig = go.Figure()
        
        # Price
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.y,
            mode='lines',
            name='Price'
        ))
        
        # Upper band
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.metadata.get('upper_band'),
            mode='lines',
            name='Upper Band',
            line=dict(dash='dash')
        ))
        
        # Lower band
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.metadata.get('lower_band'),
            mode='lines',
            name='Lower Band',
            line=dict(dash='dash')
        ))
        
        # Fill between bands
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.metadata.get('upper_band'),
            mode='lines',
            name='Bollinger Bands',
            line=dict(width=0),
            showlegend=False
        ))
        
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.metadata.get('lower_band'),
            mode='lines',
            name='Bollinger Bands',
            line=dict(width=0),
            fill='tonexty',
            fillcolor='rgba(0,100,80,0.2)',
            showlegend=False
        ))
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_fibonacci_chart(self, data: ChartData) -> go.Figure:
        """Create Fibonacci retracement chart"""
        fig = go.Figure()
        
        # Price
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.y,
            mode='lines',
            name='Price'
        ))
        
        # Fibonacci levels
        fib_levels = data.metadata.get('fibonacci_levels', {})
        for level, value in fib_levels.items():
            fig.add_hline(
                y=value,
                line_dash="dash",
                annotation_text=f"Fib {level}",
                annotation_position="right"
            )
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def _create_support_resistance_chart(self, data: ChartData) -> go.Figure:
        """Create support and resistance chart"""
        fig = go.Figure()
        
        # Price
        fig.add_trace(go.Scatter(
            x=data.x,
            y=data.y,
            mode='lines',
            name='Price'
        ))
        
        # Support levels
        support_levels = data.metadata.get('support_levels', [])
        for level in support_levels:
            fig.add_hline(
                y=level,
                line_dash="dash",
                line_color="green",
                annotation_text="Support",
                annotation_position="right"
            )
        
        # Resistance levels
        resistance_levels = data.metadata.get('resistance_levels', [])
        for level in resistance_levels:
            fig.add_hline(
                y=level,
                line_dash="dash",
                line_color="red",
                annotation_text="Resistance",
                annotation_position="right"
            )
        
        fig.update_layout(
            title=self.config.title,
            template=self.theme,
            width=self.config.width,
            height=self.config.height,
            showlegend=self.config.show_legend
        )
        
        return fig
    
    def update_chart(self, chart: go.Figure, data: ChartData) -> go.Figure:
        """Update existing chart with new data"""
        try:
            # Update data
            chart.data[0].x = data.x
            chart.data[0].y = data.y
            
            # Update layout if needed
            if self.config.title:
                chart.update_layout(title=self.config.title)
            
            return chart
            
        except Exception as e:
            self.logger.error(f"Error updating chart: {e}")
            return chart

class MatplotlibVisualizer(BaseVisualizer):
    """Matplotlib-based visualizer for static charts"""
    
    def __init__(self, config: VisualizationConfig):
        super().__init__(config)
        
        # Set style
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
    
    def create_chart(self, data: ChartData) -> plt.Figure:
        """Create Matplotlib chart from data"""
        try:
            fig, ax = plt.subplots(figsize=(self.config.width/100, self.config.height/100))
            
            if self.config.chart_type == ChartType.LINE:
                ax.plot(data.x, data.y, linewidth=self.config.line_width)
            elif self.config.chart_type == ChartType.BAR:
                ax.bar(data.x, data.y)
            elif self.config.chart_type == ChartType.SCATTER:
                ax.scatter(data.x, data.y, s=self.config.marker_size)
            elif self.config.chart_type == ChartType.HISTOGRAM:
                ax.hist(data.y, bins=30)
            elif self.config.chart_type == ChartType.BOX:
                ax.boxplot(data.y)
            else:
                raise ValueError(f"Unsupported chart type: {self.config.chart_type}")
            
            # Set labels and title
            if self.config.title:
                ax.set_title(self.config.title)
            if self.config.x_label:
                ax.set_xlabel(self.config.x_label)
            if self.config.y_label:
                ax.set_ylabel(self.config.y_label)
            
            # Set grid
            if self.config.show_grid:
                ax.grid(True)
            
            # Set legend
            if self.config.show_legend:
                ax.legend()
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Error creating chart: {e}")
            raise
    
    def update_chart(self, chart: plt.Figure, data: ChartData) -> plt.Figure:
        """Update existing chart with new data"""
        try:
            # Clear and redraw
            chart.clear()
            ax = chart.add_subplot(111)
            
            if self.config.chart_type == ChartType.LINE:
                ax.plot(data.x, data.y, linewidth=self.config.line_width)
            elif self.config.chart_type == ChartType.BAR:
                ax.bar(data.x, data.y)
            elif self.config.chart_type == ChartType.SCATTER:
                ax.scatter(data.x, data.y, s=self.config.marker_size)
            
            return chart
            
        except Exception as e:
            self.logger.error(f"Error updating chart: {e}")
            return chart

class VisualizationManager:
    """Visualization manager for multiple charts"""
    
    def __init__(self):
        self.visualizers = {}
        self.logger = get_logger("VisualizationManager")
    
    def add_visualizer(self, name: str, visualizer: BaseVisualizer):
        """Add visualizer to manager"""
        try:
            self.visualizers[name] = visualizer
            self.logger.info(f"Visualizer {name} added to manager")
        except Exception as e:
            self.logger.error(f"Error adding visualizer: {e}")
    
    def remove_visualizer(self, name: str):
        """Remove visualizer from manager"""
        try:
            if name in self.visualizers:
                del self.visualizers[name]
                self.logger.info(f"Visualizer {name} removed from manager")
        except Exception as e:
            self.logger.error(f"Error removing visualizer: {e}")
    
    def create_dashboard(self, layout: Dict[str, Any]) -> go.Figure:
        """Create dashboard with multiple charts"""
        try:
            # Create subplots
            rows = layout.get('rows', 2)
            cols = layout.get('cols', 2)
            
            fig = make_subplots(
                rows=rows, cols=cols,
                subplot_titles=layout.get('titles', []),
                specs=layout.get('specs', [])
            )
            
            # Add charts
            for i, (name, config) in enumerate(layout.get('charts', {}).items()):
                if name in self.visualizers:
                    visualizer = self.visualizers[name]
                    chart = visualizer.create_chart(config['data'])
                    
                    # Add traces to subplot
                    row = (i // cols) + 1
                    col = (i % cols) + 1
                    
                    for trace in chart.data:
                        fig.add_trace(trace, row=row, col=col)
            
            # Update layout
            fig.update_layout(
                title=layout.get('title', 'Dashboard'),
                template='plotly_white',
                width=layout.get('width', 1200),
                height=layout.get('height', 800)
            )
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Error creating dashboard: {e}")
            raise
    
    def export_dashboard(self, dashboard: go.Figure, filename: str, format: str = "html") -> str:
        """Export dashboard to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{filename}_{timestamp}.{format}"
            filepath = Path("visualizations") / filename
            filepath.parent.mkdir(exist_ok=True)
            
            if format == "html":
                dashboard.write_html(str(filepath))
            elif format == "png":
                dashboard.write_image(str(filepath))
            elif format == "pdf":
                dashboard.write_image(str(filepath), format="pdf")
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            self.logger.info(f"Dashboard exported to {filepath}")
            return str(filepath)
            
        except Exception as e:
            self.logger.error(f"Error exporting dashboard: {e}")
            return ""

# Export main classes
__all__ = [
    'BaseVisualizer',
    'PlotlyVisualizer',
    'MatplotlibVisualizer',
    'VisualizationManager',
    'VisualizationConfig',
    'ChartType',
    'VisualizationMode',
    'ChartData'
]
