import React from 'react';

const GameStatus = ({ roomData, playerInfo, teamScore, opponentScore }) => {
  const getPlayerStatus = (player) => {
    if (!player) return 'Waiting for player...';
    return `${player.name}`;
  };

  const getGameStatusIcon = () => {
    switch (roomData?.status) {
      case 'waiting':
        return '⏳';
      case 'active':
        return '🎮';
      case 'finished':
        return '🏁';
      default:
        return '❓';
    }
  };

  const getGameStatusText = () => {
    switch (roomData?.status) {
      case 'waiting':
        return 'Waiting for players...';
      case 'active':
        return 'Game in progress';
      case 'finished':
        return 'Game finished';
      default:
        return 'Unknown status';
    }
  };

  return (
    <div className="p-4 border-b border-gray-700">
      <h3 className="font-bold text-white mb-4">🎯 Game Status</h3>
      
      {/* Game State */}
      <div className="mb-4 p-3 bg-gray-700 rounded-lg">
        <div className="flex items-center space-x-2 mb-2">
          <span className="text-lg">{getGameStatusIcon()}</span>
          <span className="text-white font-medium">{getGameStatusText()}</span>
        </div>
        {roomData?.status === 'active' && (
          <div className="text-sm text-gray-400">
            Suggest fixes via chatbot to earn points!
          </div>
        )}
      </div>

      {/* Players */}
      <div className="space-y-3">
        {/* Red Team */}
        <div className="p-3 bg-red-team-900/20 border border-red-team-500/30 rounded-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-red-team-500 rounded-full"></div>
              <span className="text-red-team-400 font-medium">Red Team</span>
            </div>
            <div className="text-red-team-300 text-sm font-bold">
              {playerInfo.team === 'red' ? teamScore : opponentScore} pts
            </div>
          </div>
          <div className="text-gray-300 text-sm mt-1">
            {getPlayerStatus(roomData?.redPlayer)}
          </div>
          {playerInfo.team === 'red' && (
            <div className="text-red-team-400 text-xs mt-1 font-medium">
              👤 You
            </div>
          )}
        </div>

        {/* Blue Team */}
        <div className="p-3 bg-blue-team-900/20 border border-blue-team-500/30 rounded-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-blue-team-500 rounded-full"></div>
              <span className="text-blue-team-400 font-medium">Blue Team</span>
            </div>
            <div className="text-blue-team-300 text-sm font-bold">
              {playerInfo.team === 'blue' ? teamScore : opponentScore} pts
            </div>
          </div>
          <div className="text-gray-300 text-sm mt-1">
            {getPlayerStatus(roomData?.bluePlayer)}
          </div>
          {playerInfo.team === 'blue' && (
            <div className="text-blue-team-400 text-xs mt-1 font-medium">
              👤 You
            </div>
          )}
        </div>
      </div>

      {/* Score Progress */}
      <div className="mt-4 p-3 bg-gray-700 rounded-lg">
        <h4 className="text-white font-medium mb-2">🏆 Score Progress</h4>
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-300">Your Team:</span>
            <span className="text-lg font-bold text-green-400">{teamScore} pts</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-300">Opponent:</span>
            <span className="text-lg font-bold text-red-400">{opponentScore} pts</span>
          </div>
          <div className="w-full bg-gray-600 rounded-full h-2 mt-3">
            <div
              className="bg-green-500 h-2 rounded-full transition-all duration-300"
              style={{ width: `${Math.min(100, (teamScore / Math.max(1, teamScore + opponentScore)) * 100)}%` }}
            ></div>
          </div>
        </div>
      </div>

      {/* Tips */}
      <div className="mt-4 p-3 bg-terraform-900/20 border border-terraform-500/30 rounded-lg">
        <h4 className="text-terraform-400 font-medium mb-2">💡 How to Play</h4>
        <ul className="text-gray-300 text-xs space-y-1">
          <li>• Use chat to suggest bug fixes</li>
          <li>• Type "/suggest [your fix]" to submit</li>
          <li>• AI evaluates your suggestions</li>
          <li>• Earn points for correct fixes</li>
          <li>• Most points wins!</li>
        </ul>
      </div>
    </div>
  );
};

export default GameStatus;
