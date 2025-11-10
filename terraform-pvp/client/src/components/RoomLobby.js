import React, { useState } from 'react';

const RoomLobby = ({ onCreateRoom, onJoinRoom }) => {
  const [joinRoomId, setJoinRoomId] = useState('');
  const [joinPlayerName, setJoinPlayerName] = useState('');
  const [isJoining, setIsJoining] = useState(false);
  const [isCreating, setIsCreating] = useState(false);

  const handleJoinRoom = () => {
    if (joinRoomId.trim() && joinPlayerName.trim()) {
      setIsJoining(true);
      onJoinRoom(joinRoomId.trim(), joinPlayerName.trim());
      // Reset joining state after a delay to prevent UI issues
      setTimeout(() => setIsJoining(false), 3000);
    }
  };

  const handleCreateRoom = () => {
    setIsCreating(true);
    onCreateRoom();
    // Reset creating state after a delay to prevent UI issues
    setTimeout(() => setIsCreating(false), 3000);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="grid md:grid-cols-2 gap-8">
        {/* Create Room Card */}
        <div className="card p-6">
          <div className="text-center">
            <div className="w-16 h-16 bg-green-600 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
              </svg>
            </div>
            <h2 className="text-2xl font-bold text-white mb-2">Create New Room</h2>
            <p className="text-gray-400 mb-6">
              Start a new Terraform debugging challenge and get a Room ID to share with your opponent!
            </p>
            <button
              onClick={handleCreateRoom}
              disabled={isCreating}
              className="btn-primary w-full text-lg py-3 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isCreating ? '🔄 Creating...' : '🏗️ Create Room'}
            </button>
          </div>
        </div>

        {/* Join Room Card */}
        <div className="card p-6">
          <div className="text-center">
            <div className="w-16 h-16 bg-blue-600 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1" />
              </svg>
            </div>
            <h2 className="text-2xl font-bold text-white mb-2">Join Existing Room</h2>
            <p className="text-gray-400 mb-6">
              Enter a Room ID to join an ongoing Terraform debugging battle!
            </p>
            
            <div className="space-y-4">
              <div>
                <label className="block text-gray-300 text-sm font-medium mb-2">
                  Room ID
                </label>
                <input
                  type="text"
                  placeholder="e.g., ABC123XY"
                  value={joinRoomId}
                  onChange={(e) => setJoinRoomId(e.target.value.toUpperCase())}
                  className="input-field text-center text-lg font-mono"
                  maxLength={8}
                />
              </div>
              
              <div>
                <label className="block text-gray-300 text-sm font-medium mb-2">
                  Your Name
                </label>
                <input
                  type="text"
                  placeholder="Enter your name"
                  value={joinPlayerName}
                  onChange={(e) => setJoinPlayerName(e.target.value)}
                  className="input-field"
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      handleJoinRoom();
                    }
                  }}
                />
              </div>
              
              <button
                onClick={handleJoinRoom}
                disabled={!joinRoomId.trim() || !joinPlayerName.trim() || isJoining}
                className="btn-primary w-full text-lg py-3 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isJoining ? (
                  <div className="flex items-center justify-center">
                    <div className="loading-spinner mr-2"></div>
                    Joining...
                  </div>
                ) : (
                  '🚀 Join Room'
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Game Rules Section */}
      <div className="mt-12 card p-6">
        <h3 className="text-2xl font-bold text-white mb-4 text-center">🎮 How to Play</h3>
        <div className="grid md:grid-cols-2 gap-6">
          <div className="team-red p-4 rounded-lg">
            <h4 className="text-xl font-bold text-red-team-400 mb-3">🔴 Red Team</h4>
            <ul className="text-gray-300 space-y-2 text-sm">
              <li>• First player to join becomes Red Team</li>
              <li>• Debug Terraform modules on the left side</li>
              <li>• Find and fix 4 infrastructure bugs</li>
              <li>• Race against Blue Team to win!</li>
            </ul>
          </div>
          
          <div className="team-blue p-4 rounded-lg">
            <h4 className="text-xl font-bold text-blue-team-400 mb-3">🔵 Blue Team</h4>
            <ul className="text-gray-300 space-y-2 text-sm">
              <li>• Second player to join becomes Blue Team</li>
              <li>• Debug Terraform modules on the right side</li>
              <li>• Find and fix 4 infrastructure bugs</li>
              <li>• Compete with Red Team for victory!</li>
            </ul>
          </div>
        </div>
        
        <div className="mt-6 text-center">
          <div className="inline-flex items-center space-x-4 text-gray-400">
            <span>⏱️ 10 minutes per game</span>
            <span>•</span>
            <span>💬 Real-time chat</span>
            <span>•</span>
            <span>🔄 Live code sync</span>
            <span>•</span>
            <span>✅ Instant validation</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RoomLobby;
