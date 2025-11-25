# Quick Start Guide

Get your preflop solver viewer up and running in 3 steps.

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Add Your Solver Data

Place your HRC JSON export files in `data/raw_nodes/`:

```bash
data/raw_nodes/
├── 0.json
├── 1.json
├── 2.json
└── ...
```

**Don't have data yet?** The example file `EXAMPLE.json` is already included for testing.

## Step 3: Start the Server

```bash
cd backend
python main.py
```

You should see:

```
🚀 Starting Preflop Solver Viewer Backend
📦 Compiled database not found. Loading raw nodes...
Loaded: EXAMPLE.json
Total nodes loaded: 1

🔄 Normalizing nodes...
Normalized node: abc123def456 (player 4, 6 hands)
Total normalized nodes: 1

📖 Loading nodes into service...
Loaded 1 nodes from data/compiled/nodes.json

✅ Backend ready!

INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Step 4: Open the Web Interface

Navigate to: **http://localhost:8000**

You should see:
- A dropdown to select nodes
- A 13×13 range grid
- Hand details when you click on a hand

## Testing the API

Try these endpoints:

```bash
# List all nodes
curl http://localhost:8000/api/nodes

# Get a specific node (replace abc123 with actual node_id)
curl http://localhost:8000/api/node/abc123

# Health check
curl http://localhost:8000/api/health
```

## Troubleshooting

### No nodes showing up?

1. Check that JSON files are in `data/raw_nodes/`
2. Verify JSON is valid using a validator
3. Check backend console for error messages

### Port already in use?

Change the port in `backend/main.py`:

```python
uvicorn.run("main:app", port=8080)  # Use 8080 instead
```

### Frontend not connecting?

1. Ensure backend is running
2. Check browser console (F12) for errors
3. Verify you're accessing `http://localhost:8000`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Add more HRC solver exports to `data/raw_nodes/`
- Customize the frontend in `frontend/`
- Extend the API in `backend/routers/`

---

**Need help?** Check the code comments or refer to the main README.
