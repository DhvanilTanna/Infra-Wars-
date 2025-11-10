import React, { useState, useEffect, useRef } from 'react';

const AIAssistantChat = ({ socket, playerInfo, roomData }) => {
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [isAITyping, setIsAITyping] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    // Add welcome message based on team
    const welcomeMessage = {
      id: 'welcome',
      type: 'ai',
      message: playerInfo.team === 'red' 
        ? `🔴 **Red Team AI Assistant** ready! I'll help you find and exploit vulnerabilities in the Terraform code. Use /suggest <your_fix> to propose solutions and earn points!`
        : `🔵 **Blue Team AI Assistant** ready! I'll help you defend against attacks and fix vulnerabilities. Use /suggest <your_fix> to propose solutions and earn points!`,
      timestamp: new Date().toISOString(),
      isWelcome: true
    };

    setMessages([welcomeMessage]);

    if (socket) {
      socket.on('aiResponse', (data) => {
        if (data.playerId === playerInfo.id) {
          setIsAITyping(false);
          setMessages(prev => [...prev, {
            id: Date.now(),
            type: 'ai',
            message: data.message,
            timestamp: data.timestamp,
            points: data.points || 0
          }]);
        }
      });

      socket.on('suggestionResult', (data) => {
        if (data.playerId === playerInfo.id) {
          setMessages(prev => [...prev, {
            id: Date.now(),
            type: 'system',
            message: data.message,
            timestamp: data.timestamp,
            points: data.points || 0,
            isCorrect: data.isCorrect
          }]);
        }
      });
    }

    return () => {
      if (socket) {
        socket.off('aiResponse');
        socket.off('suggestionResult');
      }
    };
  }, [socket, playerInfo]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const sendMessage = () => {
    if (newMessage.trim() && socket) {
      const message = newMessage.trim();
      
      // Add user message to chat
      setMessages(prev => [...prev, {
        id: Date.now(),
        type: 'user',
        message: message,
        timestamp: new Date().toISOString()
      }]);

      if (message.startsWith('/suggest')) {
        // Handle suggestion command
        setIsAITyping(true);
        socket.emit('aiSuggestion', {
          roomId: roomData.roomId,
          playerId: playerInfo.id,
          playerName: playerInfo.name,
          team: playerInfo.team,
          suggestion: message.replace('/suggest', '').trim(),
          timestamp: new Date().toISOString()
        });
      } else {
        // Handle general AI chat
        setIsAITyping(true);
        socket.emit('aiChat', {
          roomId: roomData.roomId,
          playerId: playerInfo.id,
          playerName: playerInfo.name,
          team: playerInfo.team,
          message: message,
          timestamp: new Date().toISOString()
        });
      }

      setNewMessage('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const getMessageIcon = (msg) => {
    if (msg.type === 'ai') return '🤖';
    if (msg.type === 'user') return playerInfo.team === 'red' ? '🔴' : '🔵';
    if (msg.type === 'system') return msg.isCorrect ? '✅' : '❌';
    return '💬';
  };

  const getMessageClass = (msg) => {
    if (msg.type === 'user') return 'message-user';
    if (msg.type === 'ai') return 'message-ai';
    if (msg.type === 'system') return msg.isCorrect ? 'message-success' : 'message-error';
    return 'message-default';
  };

  return (
    <div className="ai-assistant-chat">
      <div className="chat-header">
        <div className="chat-title">
          <i className="fas fa-robot"></i>
          <span>AI Assistant ({playerInfo.team.toUpperCase()} Team)</span>
        </div>
        <div className="chat-status">
          {isAITyping && (
            <span className="typing-indicator">
              <i className="fas fa-ellipsis-h"></i>
              AI thinking...
            </span>
          )}
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((msg) => (
          <div key={msg.id} className={`message ${getMessageClass(msg)}`}>
            <div className="message-header">
              <span className="message-icon">{getMessageIcon(msg)}</span>
              <span className="message-sender">
                {msg.type === 'ai' ? 'AI Assistant' : 
                 msg.type === 'user' ? 'You' : 'System'}
              </span>
              {msg.points > 0 && (
                <span className="points-badge">+{msg.points} pts</span>
              )}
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
            onChange={(e) => setNewMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask AI for help or use /suggest <your_fix>..."
            className="message-input"
            maxLength={500}
          />
          <button
            onClick={sendMessage}
            disabled={!newMessage.trim() || isAITyping}
            className="send-button"
          >
            <i className="fas fa-paper-plane"></i>
          </button>
        </div>
        <div className="chat-help">
          <small>💡 Use <code>/suggest &lt;your_fix&gt;</code> to propose bug fixes and earn points!</small>
        </div>
      </div>

      <style jsx>{`
        .ai-assistant-chat {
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
          word-wrap: break-word;
        }

        .message-header {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 4px;
          font-size: 12px;
        }

        .message-icon {
          font-size: 14px;
        }

        .message-sender {
          font-weight: 600;
          color: #00d4ff;
        }

        .points-badge {
          background: #00ff00;
          color: #000;
          padding: 2px 6px;
          border-radius: 10px;
          font-size: 10px;
          font-weight: 600;
        }

        .message-time {
          color: #888;
          margin-left: auto;
        }

        .message-content {
          background: #2a2a2a;
          padding: 8px 12px;
          border-radius: 8px;
          color: #fff;
          font-size: 14px;
          line-height: 1.4;
          margin-left: 22px;
        }

        .message-user .message-content {
          background: #00d4ff;
          color: #000;
        }

        .message-ai .message-content {
          background: #4a4a4a;
          border-left: 3px solid #00d4ff;
        }

        .message-success .message-content {
          background: #004d00;
          border-left: 3px solid #00ff00;
        }

        .message-error .message-content {
          background: #4d0000;
          border-left: 3px solid #ff0040;
        }

        .chat-input {
          padding: 16px;
          background: #2a2a2a;
          border-top: 1px solid #333;
        }

        .input-container {
          display: flex;
          gap: 8px;
          margin-bottom: 8px;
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

        .chat-help {
          color: #888;
          text-align: center;
        }

        .chat-help code {
          background: #333;
          padding: 2px 4px;
          border-radius: 3px;
          font-family: monospace;
        }
      `}</style>
    </div>
  );
};

export default AIAssistantChat;
