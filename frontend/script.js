/**
 * Preflop Solver Viewer Frontend
 *
 * Handles:
 * - Loading nodes from API
 * - Rendering 13x13 range grid
 * - Displaying hand strategies
 * - Filtering by action
 */

// API base URL
const API_BASE = '/api';

// Global state
const state = {
    nodes: [],
    currentNode: null,
    currentNodeData: null,
    selectedHand: null,
    actionFilter: 'all',
    displayMode: 'best'
};

// Poker hand order for grid (pairs on diagonal, suited above, offsuit below)
const RANKS = ['A', 'K', 'Q', 'J', 'T', '9', '8', '7', '6', '5', '4', '3', '2'];

/**
 * Generate all 169 starting hands in grid order
 */
function generateHandGrid() {
    const hands = [];
    for (let row = 0; row < 13; row++) {
        for (let col = 0; col < 13; col++) {
            const rank1 = RANKS[row];
            const rank2 = RANKS[col];

            let hand;
            if (row === col) {
                // Pairs on diagonal
                hand = `${rank1}${rank2}`;
            } else if (row < col) {
                // Suited above diagonal
                hand = `${rank2}${rank1}s`;
            } else {
                // Offsuit below diagonal
                hand = `${rank1}${rank2}o`;
            }
            hands.push(hand);
        }
    }
    return hands;
}

/**
 * Initialize the application
 */
async function init() {
    console.log('Initializing Preflop Solver Viewer...');

    // Set up event listeners
    document.getElementById('node-select').addEventListener('change', onNodeChange);
    document.getElementById('action-filter').addEventListener('change', onActionFilterChange);
    document.getElementById('display-mode').addEventListener('change', onDisplayModeChange);

    // Load nodes
    await loadNodes();

    // Render initial grid
    renderGrid();
}

/**
 * Load all available nodes from API
 */
async function loadNodes() {
    try {
        const response = await fetch(`${API_BASE}/nodes`);
        const data = await response.json();

        state.nodes = data.nodes;
        console.log(`Loaded ${data.count} nodes`);

        // Populate dropdown
        const select = document.getElementById('node-select');
        select.innerHTML = '<option value="">-- Select a node --</option>';

        data.nodes.forEach(nodeId => {
            const option = document.createElement('option');
            option.value = nodeId;
            option.textContent = nodeId;
            select.appendChild(option);
        });

        // Auto-select first node if available
        if (data.nodes.length > 0) {
            select.value = data.nodes[0];
            await loadNodeData(data.nodes[0]);
        }
    } catch (error) {
        console.error('Error loading nodes:', error);
        document.getElementById('node-details').innerHTML =
            '<p style="color: red;">Error loading nodes. Is the backend running?</p>';
    }
}

/**
 * Load detailed data for a specific node
 */
async function loadNodeData(nodeId) {
    try {
        const response = await fetch(`${API_BASE}/node/${nodeId}`);
        const data = await response.json();

        state.currentNode = nodeId;
        state.currentNodeData = data;

        console.log(`Loaded node ${nodeId}:`, data);

        // Update UI
        displayNodeInfo(data);
        renderGrid();
    } catch (error) {
        console.error('Error loading node data:', error);
    }
}

/**
 * Display node information
 */
function displayNodeInfo(nodeData) {
    const detailsDiv = document.getElementById('node-details');

    const sequence = nodeData.sequence.length > 0
        ? nodeData.sequence.join(' → ')
        : 'Root (initial position)';

    const actionsHtml = nodeData.actions.map(action =>
        `<span class="action-badge">${action.action.toUpperCase()} ${action.amount > 0 ? action.amount : ''}</span>`
    ).join('');

    detailsDiv.innerHTML = `
        <p><strong>Node ID:</strong> ${nodeData.node_id}</p>
        <p><strong>Acting Player:</strong> Player ${nodeData.player}</p>
        <p><strong>Action Sequence:</strong> ${sequence}</p>
        <p><strong>Available Actions:</strong> ${actionsHtml}</p>
        <p><strong>Total Hands:</strong> ${Object.keys(nodeData.ranges || {}).length}</p>
    `;
}

/**
 * Render the 13x13 range grid
 */
function renderGrid() {
    const gridDiv = document.getElementById('range-grid');
    gridDiv.innerHTML = '';

    if (!state.currentNodeData) {
        gridDiv.innerHTML = '<p class="loading">Select a node to view ranges</p>';
        return;
    }

    const hands = generateHandGrid();
    const ranges = state.currentNodeData.ranges || {};

    hands.forEach(hand => {
        const cell = document.createElement('div');
        cell.className = 'hand-cell';
        cell.textContent = hand;
        cell.dataset.hand = hand;

        // Get strategy for this hand
        const strategy = ranges[hand];
        if (strategy) {
            applyHandStyle(cell, hand, strategy);
        }

        // Click handler
        cell.addEventListener('click', () => selectHand(hand, strategy));

        gridDiv.appendChild(cell);
    });
}

/**
 * Apply styling to a hand cell based on strategy
 */
function applyHandStyle(cell, hand, strategy) {
    const filter = state.actionFilter;
    const mode = state.displayMode;

    // Determine best action or filtered action
    let action = strategy.best_action;
    let frequency = 1.0;

    if (filter !== 'all') {
        // Filter mode - show only hands that take this action
        frequency = strategy[filter] || 0;
        if (frequency === 0) {
            cell.style.opacity = '0.2';
            return;
        }
        action = filter;
    } else if (mode === 'frequency') {
        // Show frequency of best action
        frequency = strategy[action] || 0;
    }

    // Apply color based on action
    cell.classList.add(action);

    // Apply opacity based on frequency
    if (mode === 'frequency' || filter !== 'all') {
        const opacity = 0.3 + (frequency * 0.7); // Range from 0.3 to 1.0
        cell.style.opacity = opacity;
    }

    // Store frequency for tooltip (could be added later)
    cell.dataset.freq = frequency.toFixed(2);
}

/**
 * Select a hand and display its details
 */
function selectHand(hand, strategy) {
    state.selectedHand = hand;

    // Update active state
    document.querySelectorAll('.hand-cell').forEach(cell => {
        cell.classList.remove('active');
    });
    event.target.classList.add('active');

    // Display hand details
    if (!strategy) {
        document.getElementById('hand-details').innerHTML =
            `<p><strong>${hand}</strong>: No data available</p>`;
        return;
    }

    const detailsHtml = `
        <h4>${hand}</h4>
        <p><strong>Best Action:</strong> ${strategy.best_action.toUpperCase()}</p>

        ${createStrategyBar('Fold', strategy.fold || 0, strategy.evs.fold)}
        ${createStrategyBar('Call', strategy.call || 0, strategy.evs.call)}
        ${createStrategyBar('Raise', strategy.raise || 0, strategy.evs.raise)}

        <p style="margin-top: 15px;"><strong>Expected Values:</strong></p>
        <p>Fold: ${(strategy.evs.fold || 0).toFixed(2)} |
           Call: ${(strategy.evs.call || 0).toFixed(2)} |
           Raise: ${(strategy.evs.raise || 0).toFixed(2)}</p>
    `;

    document.getElementById('hand-details').innerHTML = detailsHtml;
}

/**
 * Create a strategy bar visualization
 */
function createStrategyBar(action, frequency, ev) {
    const percentage = (frequency * 100).toFixed(1);
    const actionLower = action.toLowerCase();

    return `
        <div class="strategy-bar">
            <div class="strategy-bar-label">${action}: ${percentage}%</div>
            <div class="strategy-bar-container">
                <div class="strategy-bar-fill ${actionLower}" style="width: ${percentage}%">
                    ${percentage > 15 ? percentage + '%' : ''}
                </div>
            </div>
        </div>
    `;
}

/**
 * Event handler for node selection change
 */
async function onNodeChange(event) {
    const nodeId = event.target.value;
    if (nodeId) {
        await loadNodeData(nodeId);
    }
}

/**
 * Event handler for action filter change
 */
function onActionFilterChange(event) {
    state.actionFilter = event.target.value;
    renderGrid();
}

/**
 * Event handler for display mode change
 */
function onDisplayModeChange(event) {
    state.displayMode = event.target.value;
    renderGrid();
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', init);
