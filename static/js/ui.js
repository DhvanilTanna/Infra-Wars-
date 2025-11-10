// Global game state
let gameStats = {
    redAttacks: 0,
    redSuccess: 0,
    blueBlocks: 0,
    blueDefense: 100,
    currentMode: null
};

// Initialize the app when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing app...');

    // Hide loading screen after 2 seconds and show main app
    setTimeout(() => {
        console.log('Hiding loading screen...');
        const loadingScreen = document.getElementById('loading-screen');
        const mainApp = document.getElementById('main-app');

        if (loadingScreen) {
            loadingScreen.classList.add('d-none');
            console.log('Loading screen hidden');
        }
        if (mainApp) {
            mainApp.classList.remove('d-none');
            console.log('Main app shown');
        }
    }, 2000);

    // Add keyboard support for mode cards
    const modeCards = document.querySelectorAll('.mode-card');
    modeCards.forEach(card => {
        card.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                card.click();
            }
        });
    });
});

// Function to manually skip loading screen
function skipLoading() {
    console.log('Manually skipping loading screen...');
    const loadingScreen = document.getElementById('loading-screen');
    const mainApp = document.getElementById('main-app');

    if (loadingScreen) {
        loadingScreen.classList.add('d-none');
        console.log('Loading screen hidden manually');
    }
    if (mainApp) {
        mainApp.classList.remove('d-none');
        console.log('Main app shown manually');
    }
}

function initUI(mode) {
    gameStats.currentMode = mode;

    // Make sure main app is visible
    const mainApp = document.getElementById('main-app');
    const loadingScreen = document.getElementById('loading-screen');
    if (mainApp) mainApp.classList.remove('d-none');
    if (loadingScreen) loadingScreen.classList.add('d-none');

    // Hide mode selection and show dashboard
    const modeSelection = document.getElementById('game-mode-selection');
    const dashboard = document.getElementById('game-dashboard');

    if (modeSelection) modeSelection.classList.add('d-none');
    if (dashboard) dashboard.classList.remove('d-none');

    // Show blue team controls for PvE mode
    if (mode === 'pve') {
        const blueControls = document.getElementById('blue-controls');
        if (blueControls) blueControls.classList.remove('d-none');
    }

    // Initialize infrastructure visualization
    initInfrastructureViz();

    // Initialize code tabs
    initCodeTabs();

    // Start mission timer
    startMissionTimer();

    // Add initial intelligence message
    addIntelligenceMessage('SYSTEM', 'Mission initiated. Monitoring infrastructure for threats...', 'system');
}

function updateUI(data) {
    // Update health display
    updateHealthDisplay(data.health);

    // Update team stats
    updateTeamStats(data);

    // Update threat level
    updateThreatLevel(data.health);

    // Update code viewer
    updateCodeViewer(data);

    // Process commentary for intelligence feed
    if (data.commentary && data.commentary.length > 0) {
        const latestComment = data.commentary[data.commentary.length - 1];
        processIntelligenceMessage(latestComment);
    }

    // Update infrastructure visualization
    updateInfrastructureViz(data);
}

function updateHealthDisplay(health) {
    const healthPercentage = document.getElementById('health-percentage');
    const healthStatus = document.getElementById('health-status');
    const healthCircle = document.getElementById('health-circle');

    if (healthPercentage) healthPercentage.textContent = health;

    // Update health circle
    if (healthCircle) {
        const circumference = 2 * Math.PI * 45;
        const offset = circumference - (health / 100) * circumference;
        healthCircle.style.strokeDashoffset = offset;

        // Update color based on health
        if (health < 30) {
            healthCircle.style.stroke = 'var(--red-primary)';
            healthCircle.style.filter = 'drop-shadow(0 0 10px var(--red-glow))';
            if (healthStatus) healthStatus.textContent = 'CRITICAL';
            if (healthStatus) healthStatus.className = 'health-status text-red glow-red';
        } else if (health < 70) {
            healthCircle.style.stroke = 'var(--yellow-warning)';
            healthCircle.style.filter = 'drop-shadow(0 0 10px rgba(255, 170, 0, 0.5))';
            if (healthStatus) healthStatus.textContent = 'WARNING';
            if (healthStatus) healthStatus.className = 'health-status text-yellow';
        } else {
            healthCircle.style.stroke = 'var(--green-success)';
            healthCircle.style.filter = 'drop-shadow(0 0 10px rgba(0, 255, 136, 0.5))';
            if (healthStatus) healthStatus.textContent = 'SECURE';
            if (healthStatus) healthStatus.className = 'health-status text-green glow-green';
        }
    }
}

function updateTeamStats(data) {
    // This would be enhanced with actual game data
    const redAttacksEl = document.getElementById('red-attacks');
    const redSuccessEl = document.getElementById('red-success');
    const blueBlocksEl = document.getElementById('blue-blocks');
    const blueDefenseEl = document.getElementById('blue-defense');

    if (redAttacksEl) redAttacksEl.textContent = gameStats.redAttacks;
    if (redSuccessEl) redSuccessEl.textContent = `${Math.round((gameStats.redSuccess / Math.max(gameStats.redAttacks, 1)) * 100)}%`;
    if (blueBlocksEl) blueBlocksEl.textContent = gameStats.blueBlocks;
    if (blueDefenseEl) blueDefenseEl.textContent = `${gameStats.blueDefense}%`;
}

function updateThreatLevel(health) {
    const threatLevel = document.getElementById('threat-level');
    if (!threatLevel) return;

    if (health < 30) {
        threatLevel.textContent = 'DEFCON 1';
        threatLevel.className = 'threat-indicator text-red glow-red';
    } else if (health < 50) {
        threatLevel.textContent = 'DEFCON 2';
        threatLevel.className = 'threat-indicator text-yellow';
    } else if (health < 80) {
        threatLevel.textContent = 'DEFCON 3';
        threatLevel.className = 'threat-indicator text-yellow';
    } else {
        threatLevel.textContent = 'DEFCON 4';
        threatLevel.className = 'threat-indicator text-green glow-green';
    }
}

function updateCodeViewer(data) {
    const vulnerableCode = document.getElementById('vulnerable-code-content');
    const securedCode = document.getElementById('secured-code-content');

    if (vulnerableCode && data.vulnerable_code) {
        vulnerableCode.textContent = data.vulnerable_code;
    }

    if (securedCode && data.infrastructure) {
        securedCode.textContent = typeof data.infrastructure === 'string' ?
            data.infrastructure : JSON.stringify(data.infrastructure, null, 2);
    }
}

function initInfrastructureViz() {
    const infraViz = document.getElementById('infra-visualization');
    if (!infraViz) return;

    // Create sample infrastructure nodes
    const nodes = [
        { id: 'web-server', icon: 'fas fa-server', x: 20, y: 30, status: 'secure' },
        { id: 'database', icon: 'fas fa-database', x: 70, y: 30, status: 'secure' },
        { id: 'firewall', icon: 'fas fa-shield-alt', x: 45, y: 70, status: 'secure' },
        { id: 'load-balancer', icon: 'fas fa-balance-scale', x: 45, y: 10, status: 'secure' }
    ];

    infraViz.innerHTML = '';

    nodes.forEach(node => {
        const nodeEl = document.createElement('div');
        nodeEl.className = `infra-node ${node.status}`;
        nodeEl.style.left = `${node.x}%`;
        nodeEl.style.top = `${node.y}%`;
        nodeEl.innerHTML = `<i class="${node.icon}"></i>`;
        nodeEl.title = node.id;
        infraViz.appendChild(nodeEl);
    });

    // Add connections
    const connections = [
        { from: nodes[0], to: nodes[1] },
        { from: nodes[0], to: nodes[2] },
        { from: nodes[1], to: nodes[2] },
        { from: nodes[3], to: nodes[0] }
    ];

    connections.forEach(conn => {
        const connectionEl = document.createElement('div');
        connectionEl.className = 'infra-connection active';

        const dx = conn.to.x - conn.from.x;
        const dy = conn.to.y - conn.from.y;
        const length = Math.sqrt(dx * dx + dy * dy);
        const angle = Math.atan2(dy, dx) * 180 / Math.PI;

        connectionEl.style.left = `${conn.from.x}%`;
        connectionEl.style.top = `${conn.from.y}%`;
        connectionEl.style.width = `${length}%`;
        connectionEl.style.transform = `rotate(${angle}deg)`;
        connectionEl.style.transformOrigin = '0 50%';

        infraViz.appendChild(connectionEl);
    });
}

function updateInfrastructureViz(data) {
    // Update node status based on game state
    const nodes = document.querySelectorAll('.infra-node');
    nodes.forEach(node => {
        if (data.health < 70) {
            // Randomly compromise some nodes for visual effect
            if (Math.random() < 0.3) {
                node.classList.add('compromised');
            }
        } else {
            node.classList.remove('compromised');
        }
    });
}

function initCodeTabs() {
    const tabs = document.querySelectorAll('.code-tab');
    const panels = document.querySelectorAll('.code-panel');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const targetTab = tab.dataset.tab;

            // Remove active class from all tabs and panels
            tabs.forEach(t => t.classList.remove('active'));
            panels.forEach(p => p.classList.remove('active'));

            // Add active class to clicked tab and corresponding panel
            tab.classList.add('active');
            document.getElementById(`${targetTab}-code`).classList.add('active');
        });
    });
}

function startMissionTimer() {
    let timeLeft = 300; // 5 minutes
    const timerEl = document.getElementById('mission-timer');

    const timer = setInterval(() => {
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;

        if (timerEl) {
            timerEl.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        }

        timeLeft--;

        if (timeLeft < 0) {
            clearInterval(timer);
            if (timerEl) timerEl.textContent = '00:00';
        }
    }, 1000);
}

function addIntelligenceMessage(source, message, type = 'system') {
    const feed = document.getElementById('intelligence-feed');
    if (!feed) return;

    const messageEl = document.createElement('div');
    messageEl.className = `intel-message ${type}`;

    const timestamp = new Date().toLocaleTimeString();

    messageEl.innerHTML = `
        <div class="intel-header">
            <span class="intel-source">${source}</span>
            <span class="intel-timestamp">${timestamp}</span>
        </div>
        <div class="intel-content">${message}</div>
    `;

    feed.appendChild(messageEl);
    feed.scrollTop = feed.scrollHeight;

    // Remove old messages if too many
    const messages = feed.querySelectorAll('.intel-message');
    if (messages.length > 20) {
        messages[0].remove();
    }
}

function processIntelligenceMessage(comment) {
    if (!comment) return;

    // Parse the comment to extract source and message
    const match = comment.match(/\[(.*?)\]: (.*)/);
    if (match) {
        const source = match[1];
        const message = match[2];

        let type = 'system';
        if (source.includes('Red')) {
            type = 'red-team';
            gameStats.redAttacks++;
            if (message.includes('success') || message.includes('found')) {
                gameStats.redSuccess++;
            }
        } else if (source.includes('Blue')) {
            type = 'blue-team';
            gameStats.blueBlocks++;
        } else if (source.includes('Chaos')) {
            type = 'chaos-ai';
        }

        addIntelligenceMessage(source, message, type);
    }
}

function showAttackAnimation() {
    const overlay = document.getElementById('attack-overlay');
    if (overlay) {
        overlay.classList.remove('d-none');
        setTimeout(() => {
            overlay.classList.add('d-none');
        }, 2000);
    }
}
