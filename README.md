# Preflop Solver Viewer

A lightweight web application for viewing preflop poker solver ranges from HRC (HoldemResources Calculator) exports. Built for players who adjust GTO strategies against recreational opponents.

## Overview

This tool provides a **GTO Wizard-style preflop range viewer** using your own solver outputs. Nothing is scraped or reverse-engineered — all data comes from your exported HRC JSON files.

### Features

- 📊 **Interactive 13×13 Range Grid** - Visual representation of all 169 starting hands
- 🎯 **Action Filtering** - Filter by fold, call, or raise
- 📈 **Strategy Visualization** - Color-coded frequency bars and EV displays
- 🔄 **Multiple Nodes** - Navigate through different decision points
- ⚡ **Fast & Lightweight** - Simple HTML/JS frontend with FastAPI backend

## Project Structure

```
project/
├── backend/
│   ├── main.py              # FastAPI application entry point
│   ├── routers/
│   │   └── nodes.py         # API routes for node operations
│   ├── services/
│   │   └── node_service.py  # Business logic for node data
│   └── models/
│       └── schemas.py       # Pydantic models for API responses
├── loader/
│   ├── parse.py             # Load raw HRC JSON files
│   └── normalize.py         # Normalize into internal format
├── frontend/
│   ├── index.html           # Main UI
│   ├── styles.css           # Styling
│   └── script.js            # Frontend logic
├── data/
│   ├── raw_nodes/           # Place your HRC JSON exports here
│   └── compiled/            # Generated normalized database
├── requirements.txt         # Python dependencies
└── README.md
```

## Quick Start

### Prerequisites

- Python 3.9 or higher
- HRC JSON export files (0.json, 1.json, etc.)

### Installation

1. **Install Python dependencies:**

```bash
pip install -r requirements.txt
```

2. **Add your HRC solver exports:**

Place your JSON files in the `data/raw_nodes/` directory:

```bash
# Example structure
data/raw_nodes/
├── 0.json
├── 1.json
├── 2.json
├── ...
└── settings.json
```

### Running the Application

1. **Start the backend server:**

```bash
cd backend
python main.py
```

The server will:
- Load raw JSON files from `data/raw_nodes/`
- Normalize and compile them into `data/compiled/nodes.json`
- Start the API server on `http://localhost:8000`

2. **Open the web interface:**

Navigate to: `http://localhost:8000`

The frontend will automatically load and display your solver ranges.

## Data Format

### Input Format (HRC JSON Export)

Each HRC JSON file represents a decision node:

```json
{
  "player": 4,
  "street": 0,
  "sequence": ["R1500", "F", "F"],
  "actions": [
    {"type": "F", "amount": 0},
    {"type": "C", "amount": 1400},
    {"type": "R", "amount": 4500}
  ],
  "hands": {
    "AA": {
      "played": [0.0, 0.0, 1.0],
      "evs": [0.0, 2.45, 8.32]
    }
  }
}
```

### Internal Normalized Format

The loader converts HRC exports into:

```json
{
  "node_id": {
    "player": 4,
    "sequence": ["R1500", "F", "F"],
    "actions": [
      {"action": "fold", "amount": 0},
      {"action": "call", "amount": 1400},
      {"action": "raise", "amount": 4500}
    ],
    "ranges": {
      "AA": {
        "fold": 0.0,
        "call": 0.0,
        "raise": 1.0,
        "best_action": "raise",
        "evs": {
          "fold": 0.0,
          "call": 2.45,
          "raise": 8.32
        }
      }
    }
  }
}
```

## API Endpoints

The backend exposes the following REST API:

### `GET /api/nodes`
List all available node IDs.

**Response:**
```json
{
  "nodes": ["abc123", "def456"],
  "count": 2
}
```

### `GET /api/node/{node_id}`
Get complete node information including ranges.

**Response:**
```json
{
  "node_id": "abc123",
  "player": 4,
  "sequence": ["R1500"],
  "actions": [...],
  "ranges": {...}
}
```

### `GET /api/node/{node_id}/range`
Get only the ranges for a node.

**Response:**
```json
{
  "ranges": {
    "AA": {...},
    "KK": {...}
  }
}
```

### `GET /api/node/{node_id}/action/{action}`
Get hands that take a specific action (fold/call/raise).

**Response:**
```json
{
  "action": "raise",
  "hands": {
    "AA": 1.0,
    "KK": 1.0,
    "AKs": 0.75
  },
  "count": 3
}
```

### `GET /api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "nodes_loaded": true,
  "node_count": 8
}
```

## Usage Guide

### Viewing Ranges

1. **Select a Node** - Choose from the dropdown to load a decision point
2. **View the Grid** - 13×13 grid shows all starting hands
3. **Color Coding**:
   - 🟢 Green = Raise
   - 🔵 Blue = Call
   - 🔴 Red = Fold
   - Opacity indicates frequency (darker = higher frequency)

### Filtering

- **Filter by Action** - Show only hands that fold, call, or raise
- **Display Mode**:
  - **Best Action** - Color shows the highest EV action
  - **Frequency** - Opacity varies by action frequency
  - **Expected Value** - (Future feature)

### Hand Details

Click any hand in the grid to view:
- Action frequencies (fold/call/raise %)
- Expected value for each action
- Strategy bars showing relative frequencies

## Development

### Running in Development Mode

The FastAPI server includes auto-reload:

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Adding More Nodes

1. Export new scenarios from HRC as JSON
2. Place files in `data/raw_nodes/`
3. Restart the server (or delete `data/compiled/nodes.json` to force recompilation)

### Extending the Frontend

The frontend is vanilla JavaScript for simplicity. To add features:

- **Edit `frontend/script.js`** - Add new display modes or filters
- **Edit `frontend/styles.css`** - Customize colors and layout
- **Edit `frontend/index.html`** - Add new UI controls

## Customization

### Changing Port

Edit `backend/main.py`:

```python
uvicorn.run("main:app", host="0.0.0.0", port=8080)
```

### Adding Authentication

For production use, add authentication middleware in `backend/main.py`:

```python
from fastapi.security import HTTPBasic

security = HTTPBasic()
```

### Database Storage

Currently uses in-memory storage. To persist to SQLite:

1. Update `backend/services/node_service.py`
2. Add SQLAlchemy to `requirements.txt`
3. Create database models

## Troubleshooting

### "No nodes found" error

- Ensure JSON files are in `data/raw_nodes/`
- Check JSON files are valid (use a JSON validator)
- Restart the server

### Frontend not loading

- Check backend is running on port 8000
- Open browser console (F12) to see errors
- Verify CORS is enabled in `backend/main.py`

### "Module not found" errors

```bash
# Ensure you're in the backend directory
cd backend
python main.py

# Or use PYTHONPATH
PYTHONPATH=/path/to/project python backend/main.py
```

## Limitations (MVP)

This is a minimal viable product focused on:

✅ Preflop ranges only (no postflop)
✅ Basic visualization
✅ Local development

**Not included:**
- Postflop tree navigation
- Range vs. range equity calculations
- User accounts / authentication
- Production deployment configuration

## Future Enhancements

Potential additions:

- 📱 Mobile-responsive design improvements
- 🎨 Customizable color schemes
- 💾 SQLite database for faster loading
- 📊 Range comparison tool
- 🔐 User authentication
- 📦 Docker containerization
- 🚀 Production deployment guides

## License

This is a personal project for viewing your own solver data. Ensure you have the rights to use any solver exports you process.

## Contributing

This is a scaffolded MVP. Feel free to extend it with:

- Better error handling
- Unit tests (see pytest in requirements.txt)
- Additional visualizations
- Performance optimizations

---

**Built with:**
- FastAPI
- Vanilla JavaScript
- HRC JSON exports

For questions or issues, refer to the code comments or extend the functionality as needed.
