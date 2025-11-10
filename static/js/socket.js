const socket = io();

socket.on('connect', () => {
    console.log('Connected to WebSocket server.');
    addIntelligenceMessage('SYSTEM', 'Connected to command center', 'system');
});

socket.on('game_update', (data) => {
    console.log('Game update received:', data);
    updateUI(data);

    // Update team stats if available
    if (data.stats) {
        updateTeamStatsFromServer(data.stats);
    }
});

socket.on('attack_animation', (data) => {
    console.log('Attack detected:', data);

    // Show attack overlay
    showAttackAnimation();

    // Add dramatic effects based on severity
    if (data.severity > 20) {
        // High severity attack
        if (window.CyberAnimations) {
            window.CyberAnimations.shakeScreen(2);
            window.CyberAnimations.applyGlitchEffect('.threat-indicator');
        }
    } else if (data.severity > 10) {
        // Medium severity attack
        if (window.CyberAnimations) {
            window.CyberAnimations.shakeScreen(1);
        }
    }

    // Animate network traffic
    if (window.CyberAnimations) {
        window.CyberAnimations.animateNetworkTraffic();
    }

    // Add attack message to intelligence feed
    addIntelligenceMessage('THREAT DETECTED', `${data.type} attack in progress - Severity: ${data.severity}`, 'red-team');
});

socket.on('disconnect', () => {
    console.log('Disconnected from WebSocket server.');
    addIntelligenceMessage('SYSTEM', 'Connection to command center lost', 'system');
});

function sendCoachingCommand(team, command) {
    socket.emit(`coach_${team}`, { command: command });

    // Add immediate feedback
    const commandNames = {
        'patch_critical': 'PATCH CRITICAL VULNERABILITIES',
        'monitor_traffic': 'MONITOR NETWORK TRAFFIC',
        'firewall_lockdown': 'FIREWALL LOCKDOWN'
    };

    const commandName = commandNames[command] || command.toUpperCase();
    addIntelligenceMessage('COMMANDER', `Executing: ${commandName}`, 'blue-team');
}

function updateTeamStatsFromServer(stats) {
    // Update global game stats with server data
    if (stats.red_attacks !== undefined) gameStats.redAttacks = stats.red_attacks;
    if (stats.red_success_rate !== undefined) gameStats.redSuccess = stats.red_success_rate;
    if (stats.blue_blocks !== undefined) gameStats.blueBlocks = stats.blue_blocks;
    if (stats.blue_defense_rate !== undefined) gameStats.blueDefense = stats.blue_defense_rate;

    // Update UI elements
    const redAttacksEl = document.getElementById('red-attacks');
    const redSuccessEl = document.getElementById('red-success');
    const blueBlocksEl = document.getElementById('blue-blocks');
    const blueDefenseEl = document.getElementById('blue-defense');

    if (redAttacksEl) redAttacksEl.textContent = stats.red_attacks || 0;
    if (redSuccessEl) redSuccessEl.textContent = `${stats.red_success_rate || 0}%`;
    if (blueBlocksEl) blueBlocksEl.textContent = stats.blue_blocks || 0;
    if (blueDefenseEl) blueDefenseEl.textContent = `${stats.blue_defense_rate || 100}%`;
}
