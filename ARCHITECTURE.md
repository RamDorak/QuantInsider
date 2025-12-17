# Architecture Diagram

This document describes the system architecture.

## System Architecture

### High-Level Overview

┌─────────────────────────────────────────────────────────────┐
│                    Binance WebSocket API                    │
│                  (External Data Source)                      │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            │ WebSocket Stream
                            │ (Real-time tick data)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data Ingestion Layer                      │
│  ┌──────────────────┐      ┌──────────────────┐              │
│  │ WebSocket       │─────▶│ Ingestion        │              │
│  │ Client          │      │ Service          │              │
│  └──────────────────┘      └────────┬─────────┘              │
│                                     │                        │
│                                     │ Batched Writes        │
│                                     ▼                        │
│                            ┌──────────────────┐             │
│                            │   TickStorage    │             │
│                            │   (SQLite)       │             │
│                            └──────────────────┘             │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Query Interface
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Analytics Engine                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │ Price    │  │ Spread  │  │ Z-Score  │  │ Regression│     │
│  │ Stats    │  │         │  │          │  │          │     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │Correlation│  │  ADF    │  │ Kalman  │  │ Backtest │    │
│  │          │  │  Test   │  │ Filter  │  │          │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Results
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Alert Engine                              │
│  ┌──────────────────┐      ┌──────────────────┐              │
│  │ Alert Rules     │─────▶│ Evaluation       │              │
│  │ (Storage)       │      │ Engine           │              │
│  └──────────────────┘      └──────────────────┘             │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Analytics + Alerts
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI Chatbot Engine                         │
│  ┌──────────────────┐      ┌──────────────────┐              │
│  │ Context         │─────▶│ LLM Interface    │              │
│  │ Builder         │      │ (Gemini API)     │              │
│  └──────────────────┘      └──────────────────┘             │
│                                     │                        │
│                                     │ AI Responses           │
│                                     ▼                        │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Analytics + Alerts + AI
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Streamlit)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ Dashboard    │  │ Analytics    │  │ Alerts       │       │
│  │ Page         │  │ Page         │  │ Page         │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Chart Components (Plotly)              │    │
│  │  - Price Charts  - Correlation Heatmaps            │    │
│  │  - Spread/Z-Score - Regression Plots               │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Chatbot Interface (Streamlit)          │    │
│  │  - Context-aware trading recommendations            │    │
│  │  - Strategy suggestions and parameter optimization  │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘

## Component Details

### Data Flow

1. **Ingestion Flow**

   - WebSocket client connects to Binance
   - Receives tick data (timestamp, symbol, price, quantity)
   - Ingestion service batches ticks
   - Batches written to SQLite database
2. **Analytics Flow**

   - Frontend requests analytics for selected symbols/timeframe
   - Storage queries relevant tick data
   - Analytics engine computes statistics
   - Results returned to frontend for visualization
3. **Alert Flow**

   - User creates alert rules
   - Alert engine evaluates rules against current data
   - Triggers notifications when conditions met
   - Alert history tracked
4. **Chatbot Flow**

   - Context builder gathers current market data and analytics
   - LLM interface sends context to Gemini API
   - AI generates trading recommendations and analysis
   - Responses displayed in chatbot interface
   - User can request strategy suggestions and parameter optimization

### Data Storage Schema

**ticks table:**

- id (INTEGER PRIMARY KEY)
- timestamp (REAL) - Unix timestamp
- symbol (TEXT) - Trading pair symbol
- price (REAL) - Price at tick
- quantity (REAL) - Quantity/volume
- volume (REAL) - price * quantity
- created_at (REAL) - Record creation time

**Indexes:**

- idx_symbol_timestamp on (symbol, timestamp)
- idx_timestamp on (timestamp)

### API Interfaces

**TickStorage:**

- `insert_tick(timestamp, symbol, price, quantity)`
- `insert_batch(ticks)`
- `get_ticks(symbol, start_time, end_time, limit)`
- `get_latest_tick(symbol)`
- `get_symbols()`

**AnalyticsBase:**

- `compute(data, **kwargs) -> Dict`
- `validate_data(data, required_columns)`

**AlertEngine:**

- `add_alert(alert)`
- `evaluate_zscore(symbol, zscore)`
- `evaluate_spread(symbol1, symbol2, spread)`
- `evaluate_correlation(symbol1, symbol2, correlation)`

**ChatbotService:**

- `build_context(symbols, timeframe, analytics_data) -> Dict`
- `generate_response(context, user_query) -> str`
- `get_trading_recommendation(symbol, current_data) -> Dict`
- `suggest_strategy_parameters(strategy_type, market_data) -> Dict`

## Scalability Considerations

### Current Design (Local/Single-User)

- SQLite database
- Single ingestion thread
- In-memory analytics computation
- Streamlit single-instance

### Production Scaling Path

1. **Database**: Migrate to TimescaleDB/PostgreSQL

   - Better time-series performance
   - Horizontal scaling options
   - Partitioning by time
2. **Ingestion**: Multiple workers

   - Separate ingestion processes per symbol group
   - Message queue (Redis/RabbitMQ) for decoupling
   - Distributed storage
3. **Analytics**: Cached results

   - Redis cache for frequently computed analytics
   - Pre-computed aggregations
   - Background workers for heavy computations
4. **Frontend**: Multiple instances

   - Load balancer
   - Shared session state (Redis)
   - WebSocket connection pooling

## Extensibility Points

1. **New Data Sources**: Implement `DataSource` interface
2. **New Analytics**: Inherit from `AnalyticsBase`
3. **New Visualizations**: Add to `frontend/components/charts.py`
4. **New Alert Types**: Extend `AlertEngine.evaluate_*` methods
5. **New Chatbot Features**: Extend `ChatbotService` with additional LLM capabilities
6. **New AI Models**: Implement alternative LLM interfaces (e.g., OpenAI, Anthropic)

## Security Considerations

- No authentication (local use only)
- Input validation on user inputs
- SQL injection prevention via parameterized queries
- WebSocket connection validation

## Error Handling

- WebSocket reconnection with exponential backoff
- Database transaction rollback on errors
- Graceful degradation when data unavailable
- User-friendly error messages in UI

## Logging

- Structured logging to files
- Console output for development
- Log levels: DEBUG, INFO, WARNING, ERROR
- Log rotation for production

## Draw.io Instructions

To create the visual architecture diagram:

1. Open draw.io (https://app.diagrams.net/)
2. Create a new diagram
3. Use the following components:
   - Rectangles for services/components
   - Arrows for data flow
   - Groups for logical layers
4. Follow the structure described above
5. Export as PNG/SVG
6. Save source as `architecture.drawio`

### Suggested Layout

- Top: External systems (Binance API)
- Middle: Application layers (Ingestion, Storage, Analytics)
- Bottom: Frontend (Streamlit Dashboard)
- Left-to-right: Data flow direction

### Color Coding Suggestions

- Blue: External systems
- Green: Data storage
- Orange: Analytics/Processing
- Purple: Frontend/UI
