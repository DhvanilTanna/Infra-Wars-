const express = require('express');
const http = require('http');
const socketIo = require('socket.io');
const cors = require('cors');
const { v4: uuidv4 } = require('uuid');
const WebSocket = require('ws');
const Y = require('yjs');

const app = express();
const server = http.createServer(app);
const io = socketIo(server, {
  cors: {
    origin: "http://localhost:3000",
    methods: ["GET", "POST"]
  }
});

app.use(cors());
app.use(express.json());

// Game state management
const gameRooms = new Map();
const playerSessions = new Map();

// Room structure
class GameRoom {
  constructor(id) {
    this.id = id;
    this.players = new Map(); // socketId -> player info
    this.gameState = {
      status: 'waiting', // waiting, active, finished
      timer: 600, // 10 minutes in seconds
      startTime: null,
      redPlayer: null,
      bluePlayer: null,
      bugs: {
        red: [],
        blue: []
      },
      chat: []
    };
    // Future: Y.js document for collaborative editing
    this.timerInterval = null;
  }

  addPlayer(socketId, playerName) {
    if (this.players.size >= 2) {
      return { success: false, message: 'Room is full' };
    }

    const team = this.players.size === 0 ? 'red' : 'blue';
    const player = {
      id: socketId,
      name: playerName,
      team: team,
      bugsFixed: 0
    };

    this.players.set(socketId, player);
    
    if (team === 'red') {
      this.gameState.redPlayer = player;
    } else {
      this.gameState.bluePlayer = player;
    }

    // Start game if room is full
    if (this.players.size === 2) {
      this.startGame();
    }

    return { success: true, player, gameState: this.gameState };
  }

  removePlayer(socketId) {
    const player = this.players.get(socketId);
    if (player) {
      this.players.delete(socketId);
      
      if (player.team === 'red') {
        this.gameState.redPlayer = null;
      } else {
        this.gameState.bluePlayer = null;
      }

      // Stop game if a player leaves
      if (this.gameState.status === 'active') {
        this.stopGame();
      }
    }
  }

  startGame() {
    this.gameState.status = 'active';
    this.gameState.startTime = Date.now();
    this.startTimer();
  }

  stopGame() {
    this.gameState.status = 'finished';
    if (this.timerInterval) {
      clearInterval(this.timerInterval);
      this.timerInterval = null;
    }
  }

  startTimer() {
    this.timerInterval = setInterval(() => {
      this.gameState.timer--;
      if (this.gameState.timer <= 0) {
        this.stopGame();
        // Emit game end event
        io.to(this.id).emit('gameEnded', {
          reason: 'timeout',
          winner: this.determineWinner()
        });
      }
      // Emit timer update
      io.to(this.id).emit('timerUpdate', this.gameState.timer);
    }, 1000);
  }

  determineWinner() {
    const redFixed = this.gameState.redPlayer?.bugsFixed || 0;
    const blueFixed = this.gameState.bluePlayer?.bugsFixed || 0;
    
    if (redFixed > blueFixed) return 'red';
    if (blueFixed > redFixed) return 'blue';
    return 'tie';
  }

  addChatMessage(player, message) {
    const chatMessage = {
      id: uuidv4(),
      player: player.name,
      team: player.team,
      message: message,
      timestamp: Date.now()
    };
    this.gameState.chat.push(chatMessage);
    return chatMessage;
  }
}

// API Routes
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', rooms: gameRooms.size });
});

app.post('/api/rooms', (req, res) => {
  const roomId = uuidv4().substring(0, 8).toUpperCase();
  const room = new GameRoom(roomId);
  gameRooms.set(roomId, room);
  
  res.json({ roomId, success: true });
});

app.get('/api/rooms/:roomId', (req, res) => {
  const { roomId } = req.params;
  const room = gameRooms.get(roomId);

  if (!room) {
    return res.status(404).json({ error: 'Room not found' });
  }

  res.json({
    roomId,
    playerCount: room.players.size,
    gameState: room.gameState
  });
});

app.get('/api/files/:team/:filePath(*)', (req, res) => {
  const { team, filePath } = req.params;
  const fs = require('fs');
  const path = require('path');

  try {
    const fullPath = path.join(__dirname, 'terraform-repo', `${team}-team`, filePath);

    if (!fs.existsSync(fullPath)) {
      return res.status(404).json({ error: 'File not found' });
    }

    const content = fs.readFileSync(fullPath, 'utf8');
    res.json({ content, filePath });
  } catch (error) {
    res.status(500).json({ error: 'Failed to read file' });
  }
});

// Socket.IO connection handling
io.on('connection', (socket) => {
  console.log('Player connected:', socket.id);

  socket.on('joinRoom', ({ roomId, playerName }) => {
    const room = gameRooms.get(roomId);
    
    if (!room) {
      socket.emit('error', { message: 'Room not found' });
      return;
    }

    const result = room.addPlayer(socket.id, playerName);
    
    if (!result.success) {
      socket.emit('error', { message: result.message });
      return;
    }

    socket.join(roomId);
    playerSessions.set(socket.id, { roomId, player: result.player });
    
    // Send player their assignment
    socket.emit('playerAssigned', {
      player: result.player,
      gameState: result.gameState
    });
    
    // Notify room of new player
    io.to(roomId).emit('playerJoined', {
      player: result.player,
      gameState: result.gameState
    });

    // Future: Setup Y.js collaboration for this room
  });

  socket.on('chatMessage', ({ message }) => {
    const session = playerSessions.get(socket.id);
    if (!session) return;

    const room = gameRooms.get(session.roomId);
    if (!room) return;

    const chatMessage = room.addChatMessage(session.player, message);
    io.to(session.roomId).emit('newChatMessage', chatMessage);
  });

  socket.on('bugFixed', ({ bugId, team }) => {
    const session = playerSessions.get(socket.id);
    if (!session) return;

    const room = gameRooms.get(session.roomId);
    if (!room) return;

    // Update player's bug count
    if (team === 'red' && room.gameState.redPlayer) {
      room.gameState.redPlayer.bugsFixed++;
    } else if (team === 'blue' && room.gameState.bluePlayer) {
      room.gameState.bluePlayer.bugsFixed++;
    }

    // Check for win condition
    const totalBugs = 4; // 4 bugs per team
    const player = session.player;
    if (player.bugsFixed >= totalBugs) {
      room.stopGame();
      io.to(session.roomId).emit('gameEnded', {
        reason: 'allBugsFixed',
        winner: player.team
      });
    }

    // Emit bug fixed event
    io.to(session.roomId).emit('bugFixedUpdate', {
      team,
      bugId,
      playerBugsFixed: player.bugsFixed,
      gameState: room.gameState
    });
  });

  socket.on('validateCode', ({ code, team }) => {
    const session = playerSessions.get(socket.id);
    if (!session) return;

    const room = gameRooms.get(session.roomId);
    if (!room) return;

    // Enhanced terraform validation
    const errors = mockTerraformValidation(code, team);
    const bugStatus = checkBugsFixed(code, team);

    // Update player's bug count
    const player = session.player;
    const oldBugsFixed = player.bugsFixed || 0;
    player.bugsFixed = bugStatus.bugsFixed;

    // Update room state
    if (team === 'red' && room.gameState.redPlayer) {
      room.gameState.redPlayer.bugsFixed = bugStatus.bugsFixed;
    } else if (team === 'blue' && room.gameState.bluePlayer) {
      room.gameState.bluePlayer.bugsFixed = bugStatus.bugsFixed;
    }

    socket.emit('validationResult', {
      team,
      errors,
      isValid: errors.length === 0,
      bugsFixed: bugStatus.bugsFixed,
      totalBugs: bugStatus.totalBugs,
      isComplete: bugStatus.isComplete
    });

    // Check for win condition
    if (bugStatus.isComplete && room.gameState.status === 'active') {
      room.stopGame();
      io.to(session.roomId).emit('gameEnded', {
        reason: 'allBugsFixed',
        winner: team,
        winnerName: player.name
      });
    } else if (bugStatus.bugsFixed > oldBugsFixed) {
      // Emit bug fixed update if progress was made
      io.to(session.roomId).emit('bugFixedUpdate', {
        team,
        playerBugsFixed: bugStatus.bugsFixed,
        gameState: room.gameState
      });
    }
  });

  socket.on('disconnect', () => {
    console.log('Player disconnected:', socket.id);
    
    const session = playerSessions.get(socket.id);
    if (session) {
      const room = gameRooms.get(session.roomId);
      if (room) {
        room.removePlayer(socket.id);
        
        // Notify remaining players
        io.to(session.roomId).emit('playerLeft', {
          player: session.player,
          gameState: room.gameState
        });

        // Clean up empty rooms
        if (room.players.size === 0) {
          gameRooms.delete(session.roomId);
        }
      }
      playerSessions.delete(socket.id);
    }
  });
});

// Enhanced terraform validation function
function mockTerraformValidation(code, team) {
  const errors = [];
  const lines = code.split('\n');

  // Define bugs for each team
  const teamBugs = {
    red: [
      {
        pattern: /auto_create_subnetworks\s*=\s*false/,
        missing: true,
        message: 'Missing "auto_create_subnetworks = false" in VPC resource',
        fix: 'Add "auto_create_subnetworks = false" to prevent conflicts with custom subnets'
      },
      {
        pattern: /depends_on\s*=\s*\[.*google_compute_network/,
        missing: true,
        message: 'Missing depends_on for subnet creation',
        fix: 'Add "depends_on = [google_compute_network.vpc]" to subnet resource'
      },
      {
        pattern: /protocol\s*=\s*"all"/,
        message: 'Invalid protocol "all", use "tcp", "udp", "icmp", or "esp"',
        fix: 'Change protocol to a valid value like "tcp"'
      },
      {
        pattern: /allow\s*{[\s\S]*?}.*deny-all/,
        message: 'Firewall rule named "deny-all" should use "deny" block, not "allow"',
        fix: 'Change "allow" to "deny" for deny-all firewall rule'
      }
    ],
    blue: [
      {
        pattern: /name\s*=\s*"compute\.vmExternalIpAccess"/,
        message: 'Invalid constraint syntax - missing "constraints/" prefix',
        fix: 'Change to "constraints/compute.vmExternalIpAccess"'
      },
      {
        pattern: /enforce\s*=\s*tru[^e]/,
        message: 'Invalid boolean value "tru", should be "true"',
        fix: 'Change "tru" to "true"'
      },
      {
        pattern: /allow_all\s*=\s*"FALSE"/,
        message: 'Should be boolean false, not string "FALSE"',
        fix: 'Change "FALSE" to false (without quotes)'
      },
      {
        pattern: /key_ring\s*=/,
        missing: true,
        message: 'Missing key_ring reference in KMS key resource',
        fix: 'Add "key_ring = google_kms_key_ring.key_ring.id"'
      }
    ]
  };

  const bugs = teamBugs[team] || [];

  bugs.forEach((bug, index) => {
    if (bug.missing) {
      // Check if required pattern is missing
      const found = lines.some(line => bug.pattern.test(line));
      if (!found) {
        errors.push({
          line: 1,
          message: bug.message,
          severity: 'error',
          bugId: `${team}-bug-${index + 1}`,
          fix: bug.fix
        });
      }
    } else {
      // Check if error pattern exists
      lines.forEach((line, lineIndex) => {
        if (bug.pattern.test(line)) {
          errors.push({
            line: lineIndex + 1,
            message: bug.message,
            severity: 'error',
            bugId: `${team}-bug-${index + 1}`,
            fix: bug.fix
          });
        }
      });
    }
  });

  return errors;
}

// Check if bugs are fixed
function checkBugsFixed(code, team) {
  const errors = mockTerraformValidation(code, team);
  const totalBugs = team === 'red' ? 4 : 4;
  const bugsFixed = totalBugs - errors.length;

  return {
    bugsFixed,
    totalBugs,
    isComplete: bugsFixed === totalBugs,
    remainingErrors: errors
  };
}

const PORT = process.env.PORT || 8001;
// Create Y.js WebSocket server for collaborative editing
const yjsWss = new WebSocket.Server({ port: 8002 });
const docs = new Map();

console.log('Y.js WebSocket server running on port 8002');

yjsWss.on('connection', (ws, req) => {
  console.log('Y.js client connected:', req.url);

  const docName = req.url?.slice(1) || 'default';

  if (!docs.has(docName)) {
    docs.set(docName, new Y.Doc());
  }

  const doc = docs.get(docName);

  ws.on('message', (message) => {
    try {
      const data = new Uint8Array(message);
      Y.applyUpdate(doc, data);

      // Broadcast to all other clients
      yjsWss.clients.forEach((client) => {
        if (client !== ws && client.readyState === WebSocket.OPEN) {
          client.send(message);
        }
      });
    } catch (error) {
      console.error('Y.js message error:', error);
    }
  });

  ws.on('close', () => {
    console.log('Y.js client disconnected');
  });

  // Send current document state to new client
  const update = Y.encodeStateAsUpdate(doc);
  if (update.length > 0) {
    ws.send(update);
  }
});

yjsWss.on('error', (error) => {
  console.error('Y.js WebSocket server error:', error);
});

server.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`Y.js collaborative editing on port 8002`);
});
