import React, { useState, useEffect, useRef } from 'react';

const OpponentChat = ({ socket, playerInfo, roomData }) => {
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    if (socket) {
      socket.on('opponentMessage', (data) => {
        setMessages(prev => [...prev, {
          id: Date.now(),
          player: data.player,
          team: data.team,
          message: data.message,
          timestamp: data.timestamp,
          type: 'opponent'
        }]);
      });

      socket.on('playerTyping', (data) => {
        if (data.playerId !== playerInfo.id) {
          setIsTyping(data.isTyping);
        }
      });
    }

    return () => {
      if (socket) {
        socket.off('opponentMessage');
        socket.off('playerTyping');
      }
    };
  }, [socket, playerInfo.id]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const sendMessage = () => {
    if (newMessage.trim() && socket) {
      socket.emit('opponentMessage', {
        roomId: roomData.roomId,
        player: playerInfo.name,
        team: playerInfo.team,
        message: newMessage.trim(),
        timestamp: new Date().toISOString()
      });

      setMessages(prev => [...prev, {
        id: Date.now(),
        player: playerInfo.name,
        team: playerInfo.team,
        message: newMessage.trim(),
        timestamp: new Date().toISOString(),
        type: 'self'
      }]);

      setNewMessage('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleTyping = (value) => {
    setNewMessage(value);
    if (socket) {
      socket.emit('playerTyping', {
        roomId: roomData.roomId,
        playerId: playerInfo.id,
        isTyping: value.length > 0
      });
    }
  };

  return (
    <div className="opponent-chat">
      <div className="chat-header">
        <div className="chat-title">
          <i className="fas fa-comments"></i>
          <span>Team Communication</span>
        </div>
        <div className="chat-status">
          {isTyping && (
            <span className="typing-indicator">
              <i className="fas fa-ellipsis-h"></i>
              Opponent typing...
            </span>
          )}
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`message ${msg.type === 'self' ? 'message-self' : 'message-opponent'}`}
          >
            <div className="message-header">
              <span className={`player-name ${msg.team}-team`}>
                {msg.team === 'red' ? '🔴' : '🔵'} {msg.player}
              </span>
              <span className="message-time">
                {new Date(msg.timestamp).toLocaleTimeString()}
              </span>
            </div>
            <div className="message-content">
              {msg.message}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input">
        <div className="input-container">
          <input
            type="text"
            value={newMessage}
            onChange={(e) => handleTyping(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Message your opponent..."
            className="message-input"
            maxLength={500}
          />
          <button
            onClick={sendMessage}
            disabled={!newMessage.trim()}
            className="send-button"
          >
            <i className="fas fa-paper-plane"></i>
          </button>
        </div>
      </div>

      <style jsx>{`
        .opponent-chat {
          height: 100%;
          display: flex;
          flex-direction: column;
          background: #1a1a1a;
          border-radius: 8px;
          overflow: hidden;
        }

        .chat-header {
          padding: 12px 16px;
          background: #2a2a2a;
          border-bottom: 1px solid #333;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .chat-title {
          display: flex;
          align-items: center;
          gap: 8px;
          color: #00d4ff;
          font-weight: 600;
          font-size: 14px;
        }

        .typing-indicator {
          color: #888;
          font-size: 12px;
          font-style: italic;
        }

        .chat-messages {
          flex: 1;
          overflow-y: auto;
          padding: 16px;
          display: flex;
          flex-direction: column;
          gap: 12px;
        }

        .message {
          max-width: 80%;
          word-wrap: break-word;
        }

        .message-self {
          align-self: flex-end;
        }

        .message-opponent {
          align-self: flex-start;
        }

        .message-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 4px;
          font-size: 12px;
        }

        .player-name {
          font-weight: 600;
        }

        .player-name.red-team {
          color: #ff0040;
        }

        .player-name.blue-team {
          color: #00d4ff;
        }

        .message-time {
          color: #888;
        }

        .message-content {
          background: #2a2a2a;
          padding: 8px 12px;
          border-radius: 8px;
          color: #fff;
          font-size: 14px;
          line-height: 1.4;
        }

        .message-self .message-content {
          background: #00d4ff;
          color: #000;
        }

        .chat-input {
          padding: 16px;
          background: #2a2a2a;
          border-top: 1px solid #333;
        }

        .input-container {
          display: flex;
          gap: 8px;
        }

        .message-input {
          flex: 1;
          padding: 8px 12px;
          background: #1a1a1a;
          border: 1px solid #444;
          border-radius: 6px;
          color: #fff;
          font-size: 14px;
        }

        .message-input:focus {
          outline: none;
          border-color: #00d4ff;
        }

        .send-button {
          padding: 8px 12px;
          background: #00d4ff;
          color: #000;
          border: none;
          border-radius: 6px;
          cursor: pointer;
          font-weight: 600;
        }

        .send-button:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        .send-button:hover:not(:disabled) {
          background: #0099cc;
        }
      `}</style>
    </div>
  );
};

export default OpponentChat;
