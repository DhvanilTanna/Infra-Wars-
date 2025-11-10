import React, { useState } from 'react';

const RoomCreated = ({ roomId, onJoinRoom }) => {
  const [playerName, setPlayerName] = useState('');

  const handleJoinRoom = () => {
    if (playerName.trim()) {
      onJoinRoom(roomId, playerName.trim());
    }
  };

  const copyRoomId = () => {
    navigator.clipboard.writeText(roomId);
    // You could add a toast notification here
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="card p-8 text-center">
        <div className="w-20 h-20 bg-green-600 rounded-full flex items-center justify-center mx-auto mb-6">
          <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        </div>
        
        <h2 className="text-3xl font-bold text-white mb-4">Room Created Successfully!</h2>
        
        <div className="bg-gray-800 rounded-lg p-6 mb-6">
          <p className="text-gray-400 mb-2">Your Room ID:</p>
          <div className="flex items-center justify-center gap-4">
            <span className="text-4xl font-mono font-bold text-blue-400 tracking-wider">
              {roomId}
            </span>
            <button
              onClick={copyRoomId}
              className="p-2 bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors"
              title="Copy Room ID"
            >
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
              </svg>
            </button>
          </div>
        </div>

        <div className="bg-yellow-900/20 border border-yellow-600/30 rounded-lg p-4 mb-6">
          <p className="text-yellow-400 text-sm">
            📋 Share this Room ID with your opponent so they can join the game!
          </p>
        </div>

        <div className="space-y-4">
          <p className="text-gray-300 text-lg">Enter your name to join the room:</p>
          <input
            type="text"
            placeholder="Enter your name"
            value={playerName}
            onChange={(e) => setPlayerName(e.target.value)}
            className="w-full max-w-md mx-auto px-4 py-3 bg-gray-800 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
            maxLength={20}
            onKeyPress={(e) => e.key === 'Enter' && handleJoinRoom()}
          />
          <button
            onClick={handleJoinRoom}
            disabled={!playerName.trim()}
            className="btn-primary text-lg py-3 px-8 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            🚀 Join Room & Select Team
          </button>
        </div>
      </div>
    </div>
  );
};

export default RoomCreated;
