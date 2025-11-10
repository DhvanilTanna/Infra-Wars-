const WebSocket = require('ws');
const Y = require('yjs');
const { setupWSConnection } = require('y-websocket/bin/utils');

// Create WebSocket server for Y.js collaborative editing
const wss = new WebSocket.Server({ port: 5001 });

console.log('Y.js WebSocket server running on port 5001');

wss.on('connection', (ws, req) => {
  console.log('Y.js client connected:', req.url);
  setupWSConnection(ws, req);
});

wss.on('error', (error) => {
  console.error('Y.js WebSocket server error:', error);
});

process.on('SIGINT', () => {
  console.log('Shutting down Y.js server...');
  wss.close();
  process.exit(0);
});
