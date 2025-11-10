// PvP Mode JavaScript functionality
let socket;
let codeEditor;
let currentFile = null;
let gameState = null;
let playerTeam = null;
let playerId = null;
let gameTimer = null;
let repositoryFiles = {};

// Initialize the application
function initializeCodeEditor() {
    codeEditor = CodeMirror.fromTextArea(document.getElementById('code-content'), {
        lineNumbers: true,
        theme: 'monokai',
        mode: 'python',
        readOnly: false,
        lineWrapping: true,
        extraKeys: {
            "Ctrl-F": "findPersistent",
            "Ctrl-G": "findNext",
            "Shift-Ctrl-G": "findPrev"
        }
    });
    
    // Handle line clicks for bug reporting
    codeEditor.on('gutterClick', function(cm, line, gutter, clickEvent) {
        if (playerTeam) {
            highlightLine(line);
            showBugReportDialog(line);
        }
    });
}

function initializeSocketConnection() {
    socket = io();
    
    socket.on('connect', function() {
        console.log('Connected to PvP server');
        addEventMessage('system', 'Connected to game server');
    });
    
    socket.on('pvp_game_update', function(data) {
        updateGameState(data);
    });
    
    socket.on('pvp_bug_discovered', function(data) {
        handleBugDiscovered(data);
    });
    
    socket.on('pvp_bug_fixed', function(data) {
        handleBugFixed(data);
    });
    
    socket.on('pvp_player_joined', function(data) {
        addEventMessage(data.team, `${data.player_id} joined ${data.team.toUpperCase()} team`);
        updatePlayerCount();
    });
    
    socket.on('pvp_chat_response', function(data) {
        addChatMessage('AI Assistant', data.response, 'ai');
    });
    
    socket.on('disconnect', function() {
        console.log('Disconnected from PvP server');
        addEventMessage('system', 'Disconnected from game server');
    });
}

function initializeEventHandlers() {
    // Team join buttons
    document.getElementById('join-red-btn').addEventListener('click', function() {
        joinTeam('red');
    });
    
    document.getElementById('join-blue-btn').addEventListener('click', function() {
        joinTeam('blue');
    });
    
    // Bug reporting and fixing
    document.getElementById('report-bug-btn').addEventListener('click', function() {
        if (currentFile && codeEditor.getCursor()) {
            showBugReportDialog(codeEditor.getCursor().line);
        } else {
            alert('Please select a line in the code editor first');
        }
    });
    
    document.getElementById('fix-bug-btn').addEventListener('click', function() {
        if (playerTeam === 'blue') {
            showBugFixDialog();
        } else {
            alert('Only blue team members can fix bugs');
        }
    });
    
    // Chat functionality
    document.getElementById('send-chat-btn').addEventListener('click', sendChatMessage);
    document.getElementById('chat-input').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });
    
    // Code search
    document.getElementById('code-search').addEventListener('input', function(e) {
        searchInCode(e.target.value);
    });
}

function generatePlayerId() {
    playerId = 'player_' + Math.random().toString(36).substr(2, 9);
}

function joinTeam(team) {
    if (playerTeam) {
        alert('You are already on a team!');
        return;
    }
    
    fetch('/pvp/join_team', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            player_id: playerId,
            team: team
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            playerTeam = team;
            updateTeamUI();
            loadGameData();
            addEventMessage(team, `You joined the ${team.toUpperCase()} team!`);
        } else {
            alert(data.error || 'Failed to join team');
        }
    })
    .catch(error => {
        console.error('Error joining team:', error);
        alert('Failed to join team');
    });
}

function updateTeamUI() {
    const joinRedBtn = document.getElementById('join-red-btn');
    const joinBlueBtn = document.getElementById('join-blue-btn');
    
    if (playerTeam === 'red') {
        joinRedBtn.style.display = 'none';
        joinBlueBtn.style.display = 'none';
        document.body.classList.add('red-team-member');
    } else if (playerTeam === 'blue') {
        joinRedBtn.style.display = 'none';
        joinBlueBtn.style.display = 'none';
        document.body.classList.add('blue-team-member');
    }
}

function loadGameData() {
    fetch('/pvp/game_state')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                updateGameState(data.game_state);
                loadRepositoryFiles(data.game_state.repository_files);
            }
        })
        .catch(error => {
            console.error('Error loading game data:', error);
        });
}

function loadRepositoryFiles(files) {
    const fileList = document.getElementById('file-list');
    fileList.innerHTML = '';
    
    files.forEach(file => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.textContent = file;
        fileItem.addEventListener('click', () => loadFile(file));
        fileList.appendChild(fileItem);
    });
    
    // Load the first file by default
    if (files.length > 0) {
        loadFile(files[0]);
    }
}

function loadFile(fileName) {
    fetch('/pvp/get_file', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            file_path: fileName
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            currentFile = fileName;
            codeEditor.setValue(data.content);
            
            // Set appropriate mode based on file extension
            const mode = getCodeMirrorMode(fileName);
            codeEditor.setOption('mode', mode);
            
            // Update active file in UI
            document.querySelectorAll('.file-item').forEach(item => {
                item.classList.remove('active');
                if (item.textContent === fileName) {
                    item.classList.add('active');
                }
            });
            
            // Highlight any known vulnerabilities in this file
            highlightVulnerabilities(fileName);
        } else {
            alert(data.error || 'Failed to load file');
        }
    })
    .catch(error => {
        console.error('Error loading file:', error);
        alert('Failed to load file');
    });
}

function getCodeMirrorMode(fileName) {
    const extension = fileName.split('.').pop().toLowerCase();
    switch (extension) {
        case 'py':
            return 'python';
        case 'js':
            return 'javascript';
        case 'html':
            return 'htmlmixed';
        case 'css':
            return 'css';
        case 'json':
            return 'javascript';
        default:
            return 'text';
    }
}

function highlightVulnerabilities(fileName) {
    if (!gameState || !gameState.vulnerabilities) return;
    
    // Clear existing highlights
    codeEditor.getAllMarks().forEach(mark => mark.clear());
    
    // Highlight vulnerabilities in current file
    gameState.vulnerabilities.forEach(vuln => {
        if (vuln.file === fileName && vuln.discovered) {
            const startLine = vuln.line_range[0] - 1; // CodeMirror uses 0-based indexing
            const endLine = vuln.line_range[1] - 1;
            
            for (let line = startLine; line <= endLine; line++) {
                const className = vuln.fixed ? 'line-highlight-fixed' : 'line-highlight-vulnerable';
                codeEditor.addLineClass(line, 'background', className);
            }
        }
    });
}

function highlightLine(lineNumber) {
    // Clear previous highlights
    codeEditor.getAllMarks().forEach(mark => mark.clear());
    
    // Highlight the selected line
    codeEditor.addLineClass(lineNumber, 'background', 'line-highlight');
}

function showBugReportDialog(lineNumber) {
    const bugType = prompt('What type of vulnerability did you find?');
    if (bugType) {
        reportBug(currentFile, lineNumber + 1, bugType); // Convert to 1-based indexing
    }
}

function reportBug(fileName, lineNumber, bugType) {
    fetch('/pvp/report_bug', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            player_id: playerId,
            team: playerTeam,
            file: fileName,
            line: lineNumber,
            bug_type: bugType
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            addEventMessage(playerTeam, `Bug reported: ${bugType} at line ${lineNumber}`);
        } else {
            alert(data.error || 'Failed to report bug');
        }
    })
    .catch(error => {
        console.error('Error reporting bug:', error);
        alert('Failed to report bug');
    });
}

function showBugFixDialog() {
    const vulnerabilities = gameState.vulnerabilities.filter(v => v.discovered && !v.fixed);
    if (vulnerabilities.length === 0) {
        alert('No unfixed vulnerabilities to fix');
        return;
    }
    
    let options = 'Select a vulnerability to fix:\n';
    vulnerabilities.forEach((vuln, index) => {
        options += `${index + 1}. ${vuln.type} in ${vuln.file} (${vuln.severity})\n`;
    });
    
    const choice = prompt(options + '\nEnter the number:');
    if (choice) {
        const index = parseInt(choice) - 1;
        if (index >= 0 && index < vulnerabilities.length) {
            const fixDescription = prompt('Describe your fix:');
            if (fixDescription) {
                fixBug(vulnerabilities[index].id, fixDescription);
            }
        }
    }
}

function fixBug(bugId, fixDescription) {
    fetch('/pvp/fix_bug', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            player_id: playerId,
            bug_id: bugId,
            fix_description: fixDescription
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            addEventMessage('blue', `Bug fixed: ${data.bug_type}`);
        } else {
            alert(data.error || 'Failed to fix bug');
        }
    })
    .catch(error => {
        console.error('Error fixing bug:', error);
        alert('Failed to fix bug');
    });
}

function sendChatMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    
    if (message && playerTeam) {
        addChatMessage('You', message, 'user');
        
        fetch('/pvp/ai_assistance', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                player_id: playerId,
                team: playerTeam,
                query: message
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                addChatMessage('AI Assistant', data.response, 'ai');
            } else {
                addChatMessage('System', data.error || 'AI assistance failed', 'error');
            }
        })
        .catch(error => {
            console.error('Error getting AI assistance:', error);
            addChatMessage('System', 'Failed to get AI assistance', 'error');
        });
        
        input.value = '';
    }
}

function addChatMessage(sender, message, type) {
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${type}`;
    messageDiv.innerHTML = `<strong>${sender}:</strong> ${message}`;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function searchInCode(query) {
    if (!query) {
        codeEditor.getAllMarks().forEach(mark => mark.clear());
        return;
    }
    
    const cursor = codeEditor.getSearchCursor(query);
    codeEditor.getAllMarks().forEach(mark => mark.clear());
    
    while (cursor.findNext()) {
        codeEditor.markText(cursor.from(), cursor.to(), {
            className: 'search-highlight'
        });
    }
}

function updateGameState(state) {
    gameState = state;
    
    // Update scores
    document.getElementById('red-score').textContent = state.red_score;
    document.getElementById('blue-score').textContent = state.blue_score;
    
    // Update game status
    document.getElementById('player-count').textContent = 
        state.red_team_players.length + state.blue_team_players.length;
    document.getElementById('vuln-count').textContent = state.vulnerabilities.length;
    document.getElementById('discovered-count').textContent = 
        Object.keys(state.discovered_bugs).length;
    document.getElementById('fixed-count').textContent = 
        Object.keys(state.fixed_bugs).length;
    
    // Update vulnerability list
    updateVulnerabilityList(state.vulnerabilities);
    
    // Update events
    if (state.recent_events) {
        state.recent_events.forEach(event => {
            addEventMessage(event.team || 'system', event.message);
        });
    }
    
    // Refresh highlights if viewing a file
    if (currentFile) {
        highlightVulnerabilities(currentFile);
    }
}

function updateVulnerabilityList(vulnerabilities) {
    const vulnList = document.getElementById('vulnerability-items');
    vulnList.innerHTML = '';
    
    vulnerabilities.forEach(vuln => {
        const vulnDiv = document.createElement('div');
        vulnDiv.className = `vulnerability-item ${vuln.severity}`;
        
        if (vuln.discovered) vulnDiv.classList.add('discovered');
        if (vuln.fixed) vulnDiv.classList.add('fixed');
        
        vulnDiv.innerHTML = `
            <strong>${vuln.type}</strong><br>
            <small>${vuln.file}:${vuln.line_range[0]}-${vuln.line_range[1]}</small><br>
            <small>Severity: ${vuln.severity} | Points: ${vuln.points}</small>
        `;
        
        vulnDiv.addEventListener('click', () => {
            loadFile(vuln.file);
            setTimeout(() => {
                codeEditor.setCursor(vuln.line_range[0] - 1, 0);
                codeEditor.scrollIntoView({line: vuln.line_range[0] - 1, ch: 0});
            }, 100);
        });
        
        vulnList.appendChild(vulnDiv);
    });
}

function addEventMessage(team, message) {
    const eventsList = document.getElementById('events-list');
    const eventDiv = document.createElement('div');
    eventDiv.className = `event-item ${team}`;
    eventDiv.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
    eventsList.appendChild(eventDiv);
    eventsList.scrollTop = eventsList.scrollHeight;
    
    // Keep only last 50 events
    while (eventsList.children.length > 50) {
        eventsList.removeChild(eventsList.firstChild);
    }
}

function handleBugDiscovered(data) {
    addEventMessage(data.team, `${data.team.toUpperCase()} discovered: ${data.bug_type}`);
    if (currentFile === data.file) {
        highlightVulnerabilities(currentFile);
    }
}

function handleBugFixed(data) {
    addEventMessage('blue', `BLUE fixed: ${data.bug_type}`);
    if (currentFile === data.file) {
        highlightVulnerabilities(currentFile);
    }
}

function updatePlayerCount() {
    // This will be updated via game state updates
}

// Start the game timer
function startGameTimer(maxMinutes) {
    let timeLeft = maxMinutes * 60; // Convert to seconds
    
    gameTimer = setInterval(() => {
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;
        document.getElementById('game-timer').textContent = 
            `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        timeLeft--;
        
        if (timeLeft < 0) {
            clearInterval(gameTimer);
            alert('Game Over!');
        }
    }, 1000);
}
