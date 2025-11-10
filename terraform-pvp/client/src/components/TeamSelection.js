import React, { useState } from 'react';

const TeamSelection = ({ onJoinRoom, roomId, playerName, error }) => {
  const [selectedTeam, setSelectedTeam] = useState('');
  const [isJoining, setIsJoining] = useState(false);

  const handleJoinRoom = async () => {
    if (!selectedTeam) {
      return;
    }

    setIsJoining(true);
    try {
      await onJoinRoom(roomId, playerName, selectedTeam);
    } catch (err) {
      console.error('Failed to join room:', err);
    } finally {
      setIsJoining(false);
    }
  };

  return (
    <div className="team-selection-container">
      <div className="team-selection-card">
        <div className="card-header">
          <h2>Join Room: {roomId}</h2>
          <p>Welcome {playerName}! Choose your team and enter the battlefield!</p>
        </div>

        <div className="team-selection">
          <h3>Select Your Team</h3>
          <div className="team-options">
            <div 
              className={`team-option red-team ${selectedTeam === 'red' ? 'selected' : ''}`}
              onClick={() => !isJoining && setSelectedTeam('red')}
            >
              <div className="team-icon">🔴</div>
              <div className="team-info">
                <h4>Red Team</h4>
                <p>Exploit vulnerabilities and find security flaws</p>
                <div className="team-role">ATTACKERS</div>
              </div>
            </div>

            <div 
              className={`team-option blue-team ${selectedTeam === 'blue' ? 'selected' : ''}`}
              onClick={() => !isJoining && setSelectedTeam('blue')}
            >
              <div className="team-icon">🔵</div>
              <div className="team-info">
                <h4>Blue Team</h4>
                <p>Defend infrastructure and fix vulnerabilities</p>
                <div className="team-role">DEFENDERS</div>
              </div>
            </div>
          </div>
        </div>

        {error && (
          <div className="error-message">
            <i className="fas fa-exclamation-triangle"></i>
            {error}
          </div>
        )}

        <div className="action-buttons">
          <button
            onClick={handleJoinRoom}
            disabled={!selectedTeam || isJoining}
            className="join-button"
          >
            {isJoining ? (
              <>
                <i className="fas fa-spinner fa-spin"></i>
                Joining...
              </>
            ) : (
              <>
                <i className="fas fa-play"></i>
                Join Battle
              </>
            )}
          </button>
        </div>
      </div>

      <style jsx>{`
        .team-selection-container {
          min-height: 100vh;
          display: flex;
          align-items: center;
          justify-content: center;
          background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%);
          background-image:
            radial-gradient(circle at 20% 80%, rgba(255, 0, 64, 0.1) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(0, 212, 255, 0.1) 0%, transparent 50%);
          padding: 20px;
        }

        .team-selection-card {
          background: rgba(26, 26, 26, 0.95);
          border: 1px solid #333;
          border-radius: 12px;
          padding: 32px;
          max-width: 600px;
          width: 100%;
          box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
        }

        .card-header {
          text-align: center;
          margin-bottom: 32px;
        }

        .card-header h2 {
          color: #00d4ff;
          font-size: 28px;
          font-weight: 700;
          margin-bottom: 8px;
          font-family: 'Orbitron', monospace;
        }

        .card-header p {
          color: #cccccc;
          font-size: 16px;
        }

        .form-group {
          margin-bottom: 24px;
        }

        .form-group label {
          display: block;
          color: #ffffff;
          font-weight: 600;
          margin-bottom: 8px;
        }

        .form-group input {
          width: 100%;
          padding: 12px 16px;
          background: #2a2a2a;
          border: 1px solid #444;
          border-radius: 6px;
          color: #ffffff;
          font-size: 16px;
        }

        .form-group input:focus {
          outline: none;
          border-color: #00d4ff;
          box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.2);
        }

        .team-selection h3 {
          color: #ffffff;
          font-size: 18px;
          font-weight: 600;
          margin-bottom: 16px;
          text-align: center;
        }

        .team-options {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 16px;
          margin-bottom: 24px;
        }

        .team-option {
          background: #2a2a2a;
          border: 2px solid #444;
          border-radius: 8px;
          padding: 20px;
          cursor: pointer;
          transition: all 0.3s ease;
          display: flex;
          flex-direction: column;
          align-items: center;
          text-align: center;
        }

        .team-option:hover {
          transform: translateY(-2px);
          box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);
        }

        .team-option.red-team {
          border-color: #ff0040;
        }

        .team-option.red-team.selected {
          background: rgba(255, 0, 64, 0.1);
          border-color: #ff0040;
          box-shadow: 0 0 20px rgba(255, 0, 64, 0.3);
        }

        .team-option.blue-team {
          border-color: #00d4ff;
        }

        .team-option.blue-team.selected {
          background: rgba(0, 212, 255, 0.1);
          border-color: #00d4ff;
          box-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
        }

        .team-icon {
          font-size: 32px;
          margin-bottom: 12px;
        }

        .team-info h4 {
          color: #ffffff;
          font-size: 18px;
          font-weight: 600;
          margin-bottom: 8px;
        }

        .team-info p {
          color: #cccccc;
          font-size: 14px;
          margin-bottom: 12px;
        }

        .team-role {
          background: rgba(255, 255, 255, 0.1);
          color: #ffffff;
          padding: 4px 12px;
          border-radius: 12px;
          font-size: 12px;
          font-weight: 600;
          text-transform: uppercase;
        }

        .error-message {
          background: rgba(255, 0, 0, 0.1);
          border: 1px solid #ff4444;
          color: #ff6666;
          padding: 12px 16px;
          border-radius: 6px;
          margin-bottom: 24px;
          display: flex;
          align-items: center;
          gap: 8px;
        }

        .action-buttons {
          text-align: center;
        }

        .join-button {
          background: linear-gradient(135deg, #00d4ff, #0099cc);
          color: white;
          border: none;
          padding: 14px 32px;
          border-radius: 6px;
          font-size: 16px;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.3s ease;
          display: inline-flex;
          align-items: center;
          gap: 8px;
        }

        .join-button:hover:not(:disabled) {
          background: linear-gradient(135deg, #0099cc, #007acc);
          transform: translateY(-2px);
          box-shadow: 0 8px 16px rgba(0, 212, 255, 0.3);
        }

        .join-button:disabled {
          opacity: 0.6;
          cursor: not-allowed;
          transform: none;
        }

        @media (max-width: 640px) {
          .team-options {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </div>
  );
};

export default TeamSelection;
