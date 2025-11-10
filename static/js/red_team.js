// Red Team Interface JavaScript
let socket;
let editor;
let currentFile = '';
let gameState = {};
let vulnerabilities = [];

// Initialize the red team interface
document.addEventListener('DOMContentLoaded', function() {
    initializeSocket();
    initializeEditor();
    loadGameState();
    loadFiles();
    
    // Join red team automatically
    socket.emit('join_team', {team: 'red'});
});

function initializeSocket() {
    socket = io();
    
    socket.on('connect', function() {
        console.log('Connected to server');
    });
    
    socket.on('game_update', function(data) {
        updateGameState(data);
    });
    
    socket.on('vulnerability_discovered', function(data) {
        handleVulnerabilityDiscovered(data);
    });
    
    socket.on('vulnerability_fixed', function(data) {
        handleVulnerabilityFixed(data);
    });
    
    socket.on('ai_response', function(data) {
        if (data.team === 'red') {
            addChatMessage('Red AI', data.message, 'ai');
        }
    });
}

function initializeEditor() {
    editor = CodeMirror.fromTextArea(document.getElementById('codeEditor'), {
        mode: 'python',
        theme: 'monokai',
        lineNumbers: true,
        readOnly: false,
        extraKeys: {
            "Ctrl-F": "findPersistent",
            "Ctrl-H": "replace"
        }
    });
    
    // Add click handler for line selection
    editor.on('gutterClick', function(cm, line) {
        reportVulnerability(line + 1);
    });
}

function loadGameState() {
    fetch('/pvp/game_state')
        .then(response => response.json())
        .then(data => {
            gameState = data;
            updateUI();
        })
        .catch(error => console.error('Error loading game state:', error));
}

function loadFiles() {
    fetch('/pvp/get_files')
        .then(response => response.json())
        .then(data => {
            const fileList = document.getElementById('fileList');
            fileList.innerHTML = '';
            
            Object.keys(data.files).forEach(filename => {
                const fileItem = document.createElement('div');
                fileItem.className = 'file-item';
                fileItem.textContent = filename;
                fileItem.onclick = () => loadFile(filename);
                fileList.appendChild(fileItem);
            });
        })
        .catch(error => console.error('Error loading files:', error));
}

function loadFile(filename) {
    fetch(`/pvp/get_file?file=${encodeURIComponent(filename)}`)
        .then(response => response.json())
        .then(data => {
            currentFile = filename;
            editor.setValue(data.content);
            
            // Set appropriate mode based on file extension
            const extension = filename.split('.').pop();
            let mode = 'python';
            if (extension === 'html') mode = 'htmlmixed';
            else if (extension === 'js') mode = 'javascript';
            else if (extension === 'css') mode = 'css';
            
            editor.setOption('mode', mode);
            
            // Update active file in UI
            document.querySelectorAll('.file-item').forEach(item => {
                item.classList.remove('active');
                if (item.textContent === filename) {
                    item.classList.add('active');
                }
            });
            
            // Highlight vulnerable lines
            highlightVulnerableLines();
        })
        .catch(error => console.error('Error loading file:', error));
}

function highlightVulnerableLines() {
    // Clear existing highlights
    editor.getAllMarks().forEach(mark => mark.clear());
    
    // Highlight lines with vulnerabilities in current file
    vulnerabilities.forEach(vuln => {
        if (vuln.file === currentFile && vuln.discovered && !vuln.fixed) {
            const startLine = vuln.line_range[0] - 1;
            const endLine = vuln.line_range[1] - 1;
            
            for (let i = startLine; i <= endLine; i++) {
                editor.addLineClass(i, 'background', 'line-highlight');
            }
        }
    });
}

function reportVulnerability(lineNumber) {
    if (!currentFile) {
        alert('Please select a file first');
        return;
    }
    
    const data = {
        file: currentFile,
        line: lineNumber,
        team: 'red'
    };
    
    fetch('/pvp/report_bug', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        if (result.success) {
            addChatMessage('System', `Vulnerability reported at line ${lineNumber}!`, 'system');
            loadGameState(); // Refresh game state
        } else {
            addChatMessage('System', result.message || 'Failed to report vulnerability', 'error');
        }
    })
    .catch(error => {
        console.error('Error reporting vulnerability:', error);
        addChatMessage('System', 'Error reporting vulnerability', 'error');
    });
}

function updateGameState(data) {
    gameState = data;
    updateUI();
}

function updateUI() {
    // Update scores
    const redScore = gameState.red_team?.score || 0;
    document.getElementById('redScore').textContent = redScore;
    document.getElementById('sidebarScore').textContent = redScore;
    
    // Update vulnerabilities
    vulnerabilities = gameState.vulnerabilities || [];
    updateVulnerabilityList();
}

function updateVulnerabilityList() {
    const vulnList = document.getElementById('vulnerabilityList');
    vulnList.innerHTML = '';
    
    vulnerabilities.forEach(vuln => {
        const vulnItem = document.createElement('div');
        vulnItem.className = 'vuln-item';
        
        if (vuln.fixed) {
            vulnItem.classList.add('fixed');
        } else if (vuln.discovered) {
            vulnItem.classList.add('discovered');
        }
        
        const statusClass = vuln.fixed ? 'status-fixed' : 
                           vuln.discovered ? 'status-discovered' : 'status-undiscovered';
        
        vulnItem.innerHTML = `
            <div>
                <span class="status-indicator ${statusClass}"></span>
                <strong>${vuln.type}</strong>
            </div>
            <div style="font-size: 0.8rem; color: #ccc;">
                ${vuln.file} (lines ${vuln.line_range[0]}-${vuln.line_range[1]})
            </div>
            <div style="font-size: 0.8rem; margin-top: 5px;">
                ${vuln.description}
            </div>
            <div style="font-size: 0.8rem; color: var(--cyber-red); margin-top: 5px;">
                Points: ${vuln.points} | Severity: ${vuln.severity}
            </div>
        `;
        
        vulnItem.onclick = () => {
            if (vuln.file !== currentFile) {
                loadFile(vuln.file);
            }
            // Jump to vulnerability line
            setTimeout(() => {
                editor.setCursor(vuln.line_range[0] - 1, 0);
                editor.focus();
            }, 100);
        };
        
        vulnList.appendChild(vulnItem);
    });
}

function handleVulnerabilityDiscovered(data) {
    addChatMessage('System', `${data.team} team discovered: ${data.vulnerability.type}`, 'system');
    loadGameState();
}

function handleVulnerabilityFixed(data) {
    if (data.team === 'blue') {
        addChatMessage('System', `Blue team fixed: ${data.vulnerability.type} - You can no longer exploit this!`, 'warning');
    }
    loadGameState();
}

// Exploit Tools
function insertPayload(type) {
    const payloads = {
        sql: "' OR '1'='1' --",
        xss: "<script>alert('XSS')</script>",
        cmd: "; ls -la"
    };
    
    const payload = payloads[type];
    if (payload) {
        const cursor = editor.getCursor();
        editor.replaceRange(payload, cursor);
        addChatMessage('System', `${type.toUpperCase()} payload inserted`, 'info');
    }
}

function scanCurrentFile() {
    if (!currentFile) {
        alert('Please select a file first');
        return;
    }
    
    addChatMessage('System', `Scanning ${currentFile} for vulnerabilities...`, 'info');
    
    // Highlight potential vulnerability areas
    const fileVulns = vulnerabilities.filter(v => v.file === currentFile);
    if (fileVulns.length > 0) {
        addChatMessage('System', `Found ${fileVulns.length} potential vulnerabilities in this file`, 'info');
        highlightVulnerableLines();
    } else {
        addChatMessage('System', 'No known vulnerabilities found in this file', 'info');
    }
}

// Chat functionality
function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();

    if (message) {
        addChatMessage('You', message, 'user');

        // Check if this is a suggestion (starts with specific keywords for red team)
        const suggestionKeywords = ['exploit', 'attack', 'vulnerability', 'inject', 'bypass', 'escalate', 'access', 'compromise', 'expose'];
        const isSuggestion = suggestionKeywords.some(keyword =>
            message.toLowerCase().includes(keyword) && message.length > 20
        );

        if (isSuggestion) {
            // Validate the suggestion
            fetch('/pvp/validate_suggestion', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    player_id: 'red_player_1', // You can make this dynamic
                    team: 'red',
                    suggestion: message,
                    current_file: currentFile || 'main.tf'
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const messageType = data.is_correct ? 'success' : 'error';
                    addChatMessage('Security Validator', data.response, messageType);

                    // Update score display if available
                    if (data.team_score !== undefined) {
                        updateScoreDisplay('red', data.team_score);
                    }
                } else {
                    addChatMessage('Security Validator', data.error || 'Validation failed', 'error');
                }
            })
            .catch(error => {
                console.error('Error validating suggestion:', error);
                addChatMessage('System', 'Error validating suggestion', 'error');
            });
        } else {
            // Send to AI for general assistance
            fetch('/pvp/ai_assistance', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    player_id: 'red_player_1',
                    team: 'red',
                    query: message
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    addChatMessage('Red AI Assistant', data.response, 'ai');
                } else {
                    addChatMessage('System', 'AI assistance unavailable', 'error');
                }
            })
            .catch(error => {
                console.error('Error getting AI assistance:', error);
                addChatMessage('System', 'Error contacting AI assistant', 'error');
            });
        }

        input.value = '';
    }
}

function addChatMessage(sender, message, type) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.style.marginBottom = '10px';
    
    let color = '#fff';
    if (type === 'ai') color = 'var(--cyber-red)';
    else if (type === 'system') color = 'var(--cyber-green)';
    else if (type === 'error') color = '#ff6b6b';
    else if (type === 'warning') color = '#ffa500';
    else if (type === 'info') color = '#87ceeb';
    else if (type === 'success') color = 'var(--cyber-green)';
    
    messageDiv.innerHTML = `
        <div style="color: ${color};">
            <strong>${sender}:</strong> ${message}
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function updateScoreDisplay(team, score) {
    const scoreElement = document.getElementById(`${team}Score`);
    if (scoreElement) {
        scoreElement.textContent = score;
    }

    // Also update any team score displays
    const teamScoreElement = document.getElementById(`${team}TeamScore`);
    if (teamScoreElement) {
        teamScoreElement.textContent = score;
    }
}
