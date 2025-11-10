import React, { useState, useEffect } from 'react';
import { io } from 'socket.io-client';
import RoomLobby from './components/RoomLobby';
import RoomCreated from './components/RoomCreated';
import TeamSelection from './components/TeamSelection';
import GameRoom from './components/GameRoom';
import './index.css';

function App() {
  const [socket, setSocket] = useState(null);
  const [gameState, setGameState] = useState('lobby'); // lobby, team-selection, playing
  const [roomId, setRoomId] = useState('');
  const [playerName, setPlayerName] = useState('');
  const [playerInfo, setPlayerInfo] = useState(null);
  const [roomData, setRoomData] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    // Initialize socket connection
    const newSocket = io('http://localhost:5000');
    setSocket(newSocket);

    // Socket event listeners
    newSocket.on('connect', () => {
      console.log('Connected to server');
    });

    newSocket.on('disconnect', () => {
      console.log('Disconnected from server');
      setGameState('lobby');
      setPlayerInfo(null);
      setRoomData(null);
    });

    newSocket.on('error', (data) => {
      setError(data.message);
      setGameState('lobby');
    });

    newSocket.on('joinError', (data) => {
      setError(data.message);
      // Stay in team-selection state to allow user to try again
    });

    newSocket.on('playerAssigned', (data) => {
      setPlayerInfo(data.player);
      setRoomData(data.gameState);
      setGameState('playing');
      setError('');
    });

    newSocket.on('playerJoined', (data) => {
      console.log('Player joined:', data);
      setRoomData(data.gameState);
    });

    newSocket.on('roomUpdate', (data) => {
      console.log('Room update received:', data);
      setRoomData(data.gameState);
    });

    newSocket.on('playerLeft', (data) => {
      console.log('Player left:', data);
      setRoomData(data.gameState);
      if (data.gameState.status === 'waiting') {
        setError('Other player left the game');
      }
    });

    newSocket.on('gameEnded', (data) => {
      alert(`Game ended! Winner: ${data.winner} (${data.reason})`);
      setGameState('lobby');
      setPlayerInfo(null);
      setRoomData(null);
    });

    return () => {
      newSocket.close();
    };
  }, []);

  const createRoom = async () => {
    try {
      const response = await fetch('/api/rooms', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      const data = await response.json();

      if (data.success) {
        setRoomId(data.roomId);
        setGameState('room-created');
        setError('');
      } else {
        setError('Failed to create room');
      }
    } catch (err) {
      setError('Failed to create room');
    }
  };

  const handleRoomJoin = (roomId, playerName) => {
    setRoomId(roomId);
    setPlayerName(playerName);
    setGameState('team-selection');
    setError('');
  };

  const joinRoom = (roomId, playerName, team) => {
    if (!socket || !roomId || !playerName || !team) {
      setError('Please enter player name and select a team');
      return;
    }

    setError('');
    socket.emit('joinRoom', {
      roomId: roomId.toUpperCase(),
      playerName,
      team
    });
  };

  const leaveRoom = () => {
    if (socket) {
      socket.disconnect();
      socket.connect();
    }
    setGameState('lobby');
    setPlayerInfo(null);
    setRoomData(null);
    setRoomId('');
    setError('');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">
            🏗️ Terraform PvP Arena
          </h1>
          <p className="text-gray-300 text-lg">
            Multiplayer Infrastructure Debugging Challenge
          </p>
        </div>

        {/* Error Display */}
        {error && (
          <div className="max-w-md mx-auto mb-6 p-4 bg-red-900/30 border border-red-500 rounded-lg text-red-300">
            <p className="text-center">{error}</p>
          </div>
        )}

        {/* Game State Rendering */}
        {gameState === 'lobby' && (
          <RoomLobby
            onCreateRoom={createRoom}
            onJoinRoom={handleRoomJoin}
          />
        )}

        {gameState === 'room-created' && (
          <RoomCreated
            roomId={roomId}
            onJoinRoom={handleRoomJoin}
          />
        )}

        {gameState === 'team-selection' && (
          <TeamSelection
            roomId={roomId}
            playerName={playerName}
            onJoinRoom={joinRoom}
            error={error}
          />
        )}

        {gameState === 'playing' && socket && playerInfo && roomData && (
          <GameRoom
            socket={socket}
            playerInfo={playerInfo}
            roomData={roomData}
            onLeaveRoom={leaveRoom}
          />
        )}
      </div>
    </div>
  );
}

export default App;
