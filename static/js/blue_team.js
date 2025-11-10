// Blue Team Interface JavaScript
let socket;
let editor;
let currentFile = '';
let gameState = {};
let vulnerabilities = [];

// Initialize the blue team interface
document.addEventListener('DOMContentLoaded', function() {
    initializeSocket();
    initializeEditor();
    loadGameState();
    loadFiles();
    
    // Join blue team automatically
    socket.emit('join_team', {team: 'blue'});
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
        if (data.team === 'blue') {
            addChatMessage('Blue AI', data.message, 'ai');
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
            "Ctrl-H": "replace",
            "Ctrl-S": function(cm) {
                saveFile();
            }
        }
    });
    
    // Add change handler to detect modifications
    editor.on('change', function(cm, change) {
        // Mark file as modified
        if (currentFile) {
            markFileModified();
        }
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
        if (vuln.file === currentFile) {
            const startLine = vuln.line_range[0] - 1;
            const endLine = vuln.line_range[1] - 1;
            
            for (let i = startLine; i <= endLine; i++) {
                if (vuln.discovered && !vuln.fixed) {
                    editor.addLineClass(i, 'background', 'line-highlight');
                }
            }
        }
    });
}

function markFileModified() {
    const activeFile = document.querySelector('.file-item.active');
    if (activeFile && !activeFile.textContent.includes('*')) {
        activeFile.textContent += ' *';
    }
}

function saveFile() {
    if (!currentFile) {
        alert('No file selected');
        return;
    }
    
    const content = editor.getValue();
    
    // Check if this fixes any vulnerabilities
    checkForFixes(content);
}

function checkForFixes(content) {
    const data = {
        file: currentFile,
        content: content,
        team: 'blue'
    };
    
    fetch('/pvp/fix_bug', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        if (result.success) {
            addChatMessage('System', `Vulnerability fixed: ${result.vulnerability_type}!`, 'success');
            loadGameState(); // Refresh game state
            
            // Remove modified indicator
            const activeFile = document.querySelector('.file-item.active');
            if (activeFile) {
                activeFile.textContent = activeFile.textContent.replace(' *', '');
            }
        } else {
            addChatMessage('System', result.message || 'No vulnerabilities fixed', 'info');
        }
    })
    .catch(error => {
        console.error('Error checking fixes:', error);
        addChatMessage('System', 'Error checking for fixes', 'error');
    });
}

function updateGameState(data) {
    gameState = data;
    updateUI();
}

function updateUI() {
    // Update scores
    const blueScore = gameState.blue_team?.score || 0;
    document.getElementById('blueScore').textContent = blueScore;
    document.getElementById('sidebarScore').textContent = blueScore;
    
    // Update vulnerabilities
    vulnerabilities = gameState.vulnerabilities || [];
    updateVulnerabilityList();
    updateSecurityChecklist();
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
            <div style="font-size: 0.8rem; color: var(--cyber-blue); margin-top: 5px;">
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

function updateSecurityChecklist() {
    const checks = {
        check1: vulnerabilities.filter(v => v.type.includes('Input Validation') && v.fixed).length > 0,
        check2: vulnerabilities.filter(v => v.type.includes('SQL Injection') && v.fixed).length > 0,
        check3: vulnerabilities.filter(v => v.type.includes('XSS') && v.fixed).length > 0,
        check4: vulnerabilities.filter(v => v.type.includes('Password') && v.fixed).length > 0,
        check5: vulnerabilities.filter(v => v.type.includes('Authorization') && v.fixed).length > 0
    };
    
    Object.keys(checks).forEach(checkId => {
        const checkbox = document.getElementById(checkId);
        if (checkbox) {
            checkbox.checked = checks[checkId];
        }
    });
}

function handleVulnerabilityDiscovered(data) {
    if (data.team === 'red') {
        addChatMessage('System', `Red team discovered: ${data.vulnerability.type} - Fix it quickly!`, 'warning');
    }
    loadGameState();
}

function handleVulnerabilityFixed(data) {
    addChatMessage('System', `${data.team} team fixed: ${data.vulnerability.type}`, 'success');
    loadGameState();
}

// Defense Tools
function scanForVulnerabilities() {
    if (!currentFile) {
        alert('Please select a file first');
        return;
    }
    
    addChatMessage('System', `Scanning ${currentFile} for security issues...`, 'info');
    
    const fileVulns = vulnerabilities.filter(v => v.file === currentFile && !v.fixed);
    if (fileVulns.length > 0) {
        addChatMessage('System', `Found ${fileVulns.length} security issues in this file`, 'warning');
        highlightVulnerableLines();
        
        // Show first vulnerability
        if (fileVulns[0]) {
            editor.setCursor(fileVulns[0].line_range[0] - 1, 0);
            editor.focus();
        }
    } else {
        addChatMessage('System', 'No security issues found in this file', 'success');
    }
}

function suggestFix() {
    if (!currentFile) {
        alert('Please select a file first');
        return;
    }
    
    const fileVulns = vulnerabilities.filter(v => v.file === currentFile && !v.fixed);
    if (fileVulns.length > 0) {
        const vuln = fileVulns[0];
        let suggestion = '';
        
        switch (vuln.type) {
            case 'SQL Injection':
                suggestion = 'Use parameterized queries instead of string concatenation. Replace f"SELECT * FROM table WHERE column = \'{value}\'" with cursor.execute("SELECT * FROM table WHERE column = ?", (value,))';
                break;
            case 'Cross-Site Scripting (XSS)':
                suggestion = 'Escape HTML output. Use {{ variable|e }} in templates or html.escape() in Python';
                break;
            case 'Weak Password Hashing':
                suggestion = 'Replace MD5 with bcrypt: import bcrypt; bcrypt.hashpw(password.encode(), bcrypt.gensalt())';
                break;
            case 'Hardcoded Secret Key':
                suggestion = 'Use environment variables: app.secret_key = os.environ.get("SECRET_KEY")';
                break;
            case 'Command Injection':
                suggestion = 'Validate input and use subprocess with shell=False: subprocess.run([command, arg1, arg2], shell=False)';
                break;
            default:
                suggestion = 'Review the code for security best practices and input validation';
        }
        
        addChatMessage('Blue AI', `Fix suggestion for ${vuln.type}: ${suggestion}`, 'ai');
    } else {
        addChatMessage('System', 'No vulnerabilities found in current file', 'info');
    }
}

function validateCode() {
    if (!currentFile) {
        alert('Please select a file first');
        return;
    }
    
    const content = editor.getValue();
    addChatMessage('System', 'Validating code for security issues...', 'info');
    
    // Simple validation checks
    const issues = [];
    if (content.includes('md5(') || content.includes('hashlib.md5')) {
        issues.push('Weak hashing algorithm detected (MD5)');
    }
    if (content.includes('shell=True')) {
        issues.push('Dangerous shell execution detected');
    }
    if (content.includes('|safe')) {
        issues.push('Unsafe template rendering detected');
    }
    if (content.includes('f"SELECT') || content.includes('f\'SELECT')) {
        issues.push('Potential SQL injection detected');
    }
    
    if (issues.length > 0) {
        addChatMessage('System', `Security issues found: ${issues.join(', ')}`, 'warning');
    } else {
        addChatMessage('System', 'No obvious security issues detected', 'success');
    }
}

function securityAudit() {
    addChatMessage('System', 'Running security audit...', 'info');
    
    const totalVulns = vulnerabilities.length;
    const fixedVulns = vulnerabilities.filter(v => v.fixed).length;
    const discoveredVulns = vulnerabilities.filter(v => v.discovered).length;
    
    addChatMessage('System', `Security Audit Results:`, 'info');
    addChatMessage('System', `- Total vulnerabilities: ${totalVulns}`, 'info');
    addChatMessage('System', `- Fixed: ${fixedVulns}`, 'success');
    addChatMessage('System', `- Discovered by red team: ${discoveredVulns}`, 'warning');
    addChatMessage('System', `- Security score: ${Math.round((fixedVulns / totalVulns) * 100)}%`, 'info');
}

// Chat functionality
function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();

    if (message) {
        addChatMessage('You', message, 'user');

        // Check if this is a suggestion (starts with specific keywords)
        const suggestionKeywords = ['fix', 'secure', 'change', 'update', 'remove', 'add', 'set', 'configure', 'enable', 'disable'];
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
                    player_id: 'blue_player_1', // You can make this dynamic
                    team: 'blue',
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
                        updateScoreDisplay('blue', data.team_score);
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
                    player_id: 'blue_player_1',
                    team: 'blue',
                    query: message
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    addChatMessage('Blue AI Assistant', data.response, 'ai');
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
    if (type === 'ai') color = 'var(--cyber-blue)';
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
