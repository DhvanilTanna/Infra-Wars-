import React, { useState, useEffect, useRef } from 'react';
import MonacoEditor from '@monaco-editor/react';
import OpponentChat from './OpponentChat';
import AIAssistantChat from './AIAssistantChat';
import GameStatus from './GameStatus';
import './VSCodeLayout.css';

const GameRoom = ({ socket, playerInfo, roomData, onLeaveRoom }) => {
  const [currentFile, setCurrentFile] = useState('');
  const [editorContent, setEditorContent] = useState('');
  const [files, setFiles] = useState({});
  const [openTabs, setOpenTabs] = useState([]);
  const [validationErrors, setValidationErrors] = useState([]);
  const [timer, setTimer] = useState(600);
  const [gameStatus, setGameStatus] = useState(roomData?.status || 'waiting');
  const [bugsFixed, setBugsFixed] = useState(0);
  const [teamScore, setTeamScore] = useState(0);
  const [opponentScore, setOpponentScore] = useState(0);
  const [suggestions, setSuggestions] = useState([]);
  const [activeChat, setActiveChat] = useState('ai'); // 'ai' or 'opponent'
  const [opponentJoined, setOpponentJoined] = useState(false);
  const [playersCount, setPlayersCount] = useState(1);
  const [opponentInfo, setOpponentInfo] = useState(null);
  const editorRef = useRef(null);

  // Y.js collaborative editing state (temporarily disabled)
  const ydocRef = useRef(null);
  const providerRef = useRef(null);
  const bindingRef = useRef(null);
  const [isCollaborativeMode, setIsCollaborativeMode] = useState(false);

  // Initialize files with AI-generated content
  useEffect(() => {
    if (!playerInfo?.team || !socket) return;

    console.log('Requesting AI-generated infrastructure for team:', playerInfo.team);

    // Request AI-generated infrastructure from backend
    socket.emit('generateInfrastructure', {
      team: playerInfo.team,
      roomId: roomData?.roomId
    });

    // Listen for generated infrastructure
    socket.on('infrastructureGenerated', (data) => {
      console.log('Received AI-generated infrastructure:', data);
      if (data.files) {
        setFiles(data.files);
        // Set first file as default
        const firstFile = Object.keys(data.files)[0];
        if (firstFile) {
          setCurrentFile(firstFile);
          setEditorContent(data.files[firstFile]);
          setOpenTabs([firstFile]);
        }
      }
    });

    return () => {
      socket.off('infrastructureGenerated');
    };
  }, [playerInfo?.team, socket, roomData?.roomId]);

  // Fallback initialization if AI generation fails
  useEffect(() => {
    if (!playerInfo?.team || Object.keys(files).length > 0) return;

    // Simple fallback while waiting for AI generation
    const fallbackFiles = {
        'main.tf': `# ${playerInfo.team.toUpperCase()} Team Infrastructure
# Loading AI-generated content...

# Please wait while AI generates your infrastructure scenario...
# This will include realistic GCP resources with embedded vulnerabilities
# for your cybersecurity training exercise.

resource "google_compute_network" "placeholder" {
  name = "loading-${playerInfo.team}"
}`,
        'variables.tf': `# ${playerInfo.team.toUpperCase()} Team Variables
# Loading AI-generated variables...

variable "project_id" {
  description = "The GCP project ID"
  type        = string
}`,
        'vpc.tf': `# ${playerInfo.team.toUpperCase()} Team VPC Configuration
# Loading AI-generated VPC configuration...

resource "google_compute_network" "placeholder" {
  name = "loading-vpc-${playerInfo.team}"
}`,
        'firewall.tf': `# ${playerInfo.team.toUpperCase()} Team Firewall Rules
# Loading AI-generated firewall rules...

resource "google_compute_firewall" "placeholder" {
  name = "loading-firewall-${playerInfo.team}"
}`,
        'compute.tf': `# ${playerInfo.team.toUpperCase()} Team Compute Resources
# Loading AI-generated compute resources...

resource "google_compute_instance" "placeholder" {
  name = "loading-compute-${playerInfo.team}"
}`,
        'outputs.tf': `# ${playerInfo.team.toUpperCase()} Team Outputs
# Loading AI-generated outputs...

output "network_id" {
  description = "Network ID"
  value       = "loading..."
}`
      };

      console.log('Initializing files for team:', playerInfo.team);
      console.log('Sample files:', Object.keys(sampleFiles));
      setFiles(sampleFiles);
      setCurrentFile('main.tf');
      setEditorContent(sampleFiles['main.tf']);
      setOpenTabs(['main.tf']);
    };

    initializeFiles();
  }, [playerInfo.team]);

  // Initialize Y.js collaborative editing (temporarily disabled)
  useEffect(() => {
    // Collaborative editing temporarily disabled for Flask integration
    console.log('Y.js collaborative editing disabled for Flask integration');
    return () => {
      // Cleanup Y.js resources
      if (bindingRef.current) {
        bindingRef.current.destroy();
        bindingRef.current = null;
      }
      if (providerRef.current) {
        providerRef.current.destroy();
        providerRef.current = null;
      }
      if (ydocRef.current) {
        ydocRef.current.destroy();
        ydocRef.current = null;
      }
      setIsCollaborativeMode(false);
    };
  }, [roomData?.roomId, currentFile]);

  // Socket event listeners
  useEffect(() => {
    if (!socket) return;
    console.log('Setting up socket listeners for GameRoom');

    socket.on('roomUpdate', (data) => {
      console.log('Room update received:', data);
      const gameState = data.gameState;
      setPlayersCount(gameState.playersCount || 1);
      setGameStatus(gameState.status);

      // Check if opponent joined
      if (gameState.playersCount === 2) {
        setOpponentJoined(true);
        // Find opponent info
        const players = Object.values(gameState.players);
        const opponent = players.find(p => p.team !== playerInfo.team);
        setOpponentInfo(opponent);
      }
    });

    socket.on('timerUpdate', (data) => {
      console.log('Timer update received:', data);
      setTimer(data.timer);
    });

    socket.on('gameStart', (data) => {
      console.log('Game start received:', data);
      setGameStatus('playing');
      setTimer(data.timer || 600);
    });

    socket.on('gameEnd', (data) => {
      console.log('Game end received:', data);
      setGameStatus('finished');
      alert(`Game ended! ${data.message}`);
    });

    socket.on('bugFixedUpdate', (data) => {
      if (data.team === playerInfo.team) {
        setBugsFixed(data.playerBugsFixed);
      }
    });

    socket.on('validationResult', (data) => {
      if (data.team === playerInfo.team) {
        setValidationErrors(data.errors);
      }
    });

    socket.on('chatMessage', (data) => {
      if (data.type === 'suggestion') {
        setSuggestions(prev => [...prev, data]);
      }
    });

    socket.on('scoreUpdate', (data) => {
      if (data.team === playerInfo.team) {
        setTeamScore(prev => prev + data.points);
      } else {
        setOpponentScore(prev => prev + data.points);
      }
    });

    return () => {
      socket.off('timerUpdate');
      socket.off('gameStart');
      socket.off('gameEnd');
      socket.off('bugFixedUpdate');
      socket.off('validationResult');
      socket.off('chatMessage');
      socket.off('scoreUpdate');
    };
  }, [socket, playerInfo.team]);

  // Editor is now read-only - players suggest fixes via chatbot
  const handleEditorChange = (value) => {
    // Editor is read-only in the new chatbot-based gameplay
    console.log('Editor is read-only. Use chatbot to suggest fixes.');
  };

  const handleFileSelect = (fileName) => {
    // Add to tabs if not already open
    if (!openTabs.includes(fileName)) {
      setOpenTabs(prev => [...prev, fileName]);
    }

    setCurrentFile(fileName);
    setEditorContent(files[fileName] || '');
  };

  const handleTabClose = (fileName, event) => {
    event.stopPropagation();

    const newTabs = openTabs.filter(tab => tab !== fileName);
    setOpenTabs(newTabs);

    // If closing current file, switch to another tab
    if (fileName === currentFile && newTabs.length > 0) {
      const newCurrentFile = newTabs[newTabs.length - 1];
      setCurrentFile(newCurrentFile);
      setEditorContent(files[newCurrentFile] || '');
    } else if (newTabs.length === 0) {
      setCurrentFile('');
      setEditorContent('');
    }
  };

  const handleTabSwitch = (fileName) => {
    setCurrentFile(fileName);
    setEditorContent(files[fileName] || '');
  };

  const validateCode = () => {
    socket.emit('validateCode', {
      code: editorContent,
      team: playerInfo.team
    });
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const getTimerClass = () => {
    if (timer <= 60) return 'timer danger';
    if (timer <= 180) return 'timer warning';
    return 'timer';
  };

  return (
    <div className="vscode-container">
      {/* VS Code Title Bar */}
      <div className="vscode-titlebar">
        <div className="titlebar-left">
          <div className="window-controls">
            <div className="control close"></div>
            <div className="control minimize"></div>
            <div className="control maximize"></div>
          </div>
          <span className="app-title">
            Terraform PvP Arena - {playerInfo.team.toUpperCase()} TEAM
          </span>
        </div>
        <div className="titlebar-right">
          <div className="game-status">
            {opponentJoined ? (
              <span className="opponent-status connected">
                🟢 Opponent: {opponentInfo?.name} ({opponentInfo?.team?.toUpperCase()})
              </span>
            ) : (
              <span className="opponent-status waiting">
                🟡 Waiting for opponent... ({playersCount}/2)
              </span>
            )}
          </div>
          <div className="timer">⏱️ {formatTime(timer)}</div>
          <div className="bugs-counter">🐛 {bugsFixed}/12</div>
          <div className="score-display">
            Score: {teamScore} | Opponent: {opponentScore}
          </div>
          <button onClick={onLeaveRoom} className="leave-btn">Leave Room</button>
        </div>
      </div>

      {/* VS Code Layout */}
      <div className="vscode-layout">
        {/* Activity Bar */}
        <div className="activity-bar">
          <div className="activity-item active">
            <i className="fas fa-file-code"></i>
          </div>
          <div className="activity-item">
            <i className="fas fa-comments"></i>
          </div>
          <div className="activity-item">
            <i className="fas fa-bug"></i>
          </div>
        </div>

        {/* Sidebar */}
        <div className="sidebar">
          <div className="sidebar-header">
            <span>EXPLORER</span>
          </div>
          <div className="file-explorer">
            <div className="folder-header">
              <i className="fas fa-folder-open"></i>
              <span>terraform-project</span>
            </div>
            {Object.keys(files).map((fileName) => (
              <div
                key={fileName}
                onClick={() => handleFileSelect(fileName)}
                className={`file-item ${currentFile === fileName ? 'active' : ''}`}
              >
                <i className="fas fa-file-code"></i>
                <span>{fileName.split('/').pop()}</span>
              </div>
            ))}
          </div>

          {/* Game Status in Sidebar */}
          <div className="game-status-panel">
            <GameStatus
              roomData={roomData}
              playerInfo={playerInfo}
              teamScore={teamScore}
              opponentScore={opponentScore}
            />
          </div>
        </div>

        {/* Main Editor Area */}
        <div className="editor-area">
          {/* Tab Bar */}
          <div className="tab-bar">
            {openTabs.map((fileName) => (
              <div
                key={fileName}
                onClick={() => handleTabSwitch(fileName)}
                className={`tab ${currentFile === fileName ? 'active' : ''}`}
              >
                <i className="fas fa-file-code"></i>
                <span>{fileName.split('/').pop()}</span>
                {openTabs.length > 1 && (
                  <i
                    className="fas fa-times tab-close"
                    onClick={(e) => handleTabClose(fileName, e)}
                  ></i>
                )}
              </div>
            ))}
          </div>
          {/* Monaco Editor */}
          <div className="editor-container">
            <MonacoEditor
              height="100%"
              language="hcl"
              theme="vs-dark"
              value={editorContent}
              onChange={handleEditorChange}
              onMount={(editor) => {
                editorRef.current = editor;
                console.log('Monaco Editor mounted in VS Code layout');
              }}
              options={{
                readOnly: true,
                contextmenu: false,
                fontSize: 14,
                fontFamily: 'JetBrains Mono, Monaco, Cascadia Code, Roboto Mono, monospace',
                minimap: { enabled: true },
                scrollBeyondLastLine: false,
                automaticLayout: true,
                wordWrap: 'on',
                lineNumbers: 'on',
                folding: true,
                selectOnLineNumbers: true,
                matchBrackets: 'always',
                autoIndent: 'full',
                formatOnPaste: true,
                formatOnType: true,
              }}
            />
          </div>
        </div>

        {/* Dual Chat Panel */}
        <div className="chat-panel">
          <div className="chat-tabs">
            <button
              className={`chat-tab ${activeChat === 'ai' ? 'active' : ''}`}
              onClick={() => setActiveChat('ai')}
            >
              <i className="fas fa-robot"></i>
              AI Assistant
            </button>
            <button
              className={`chat-tab ${activeChat === 'opponent' ? 'active' : ''}`}
              onClick={() => setActiveChat('opponent')}
            >
              <i className="fas fa-comments"></i>
              Team Chat
            </button>
          </div>

          <div className="chat-content">
            {activeChat === 'ai' ? (
              <AIAssistantChat
                socket={socket}
                playerInfo={playerInfo}
                roomData={roomData}
              />
            ) : (
              <OpponentChat
                socket={socket}
                playerInfo={playerInfo}
                roomData={roomData}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default GameRoom;
