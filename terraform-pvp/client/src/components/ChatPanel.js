import React, { useState, useEffect, useRef } from 'react';

const ChatPanel = ({ socket, playerInfo }) => {
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const messagesEndRef = useRef(null);

  useEffect(() => {
    if (!socket) return;

    socket.on('chatMessage', (message) => {
      setMessages(prev => [...prev, message]);
    });

    return () => {
      socket.off('chatMessage');
    };
  }, [socket]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const sendMessage = () => {
    if (newMessage.trim() && socket) {
      socket.emit('chatMessage', {
        roomId: playerInfo.roomId,
        message: newMessage.trim(),
        playerName: playerInfo.name,
        team: playerInfo.team
      });
      setNewMessage('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  return (
    <div className="flex-1 flex flex-col border-t border-gray-700">
      {/* Chat Header */}
      <div className="p-4 border-b border-gray-700">
        <h3 className="font-bold text-white">💬 Team Chat</h3>
        <p className="text-gray-400 text-sm">
          Communicate with your opponent
        </p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {messages.length === 0 ? (
          <div className="text-center text-gray-500 text-sm">
            <div className="mb-2">🤝</div>
            <p>No messages yet. Say hello to your opponent!</p>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`chat-message ${message.team}`}
            >
              <div className="flex items-center justify-between mb-1">
                <div className="flex items-center space-x-2">
                  <span className={`w-2 h-2 rounded-full ${
                    message.team === 'red' ? 'bg-red-team-500' : 'bg-blue-team-500'
                  }`}></span>
                  <span className="font-medium text-sm">
                    {message.player}
                  </span>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${
                    message.team === 'red' 
                      ? 'bg-red-team-900/50 text-red-team-300'
                      : 'bg-blue-team-900/50 text-blue-team-300'
                  }`}>
                    {message.team.toUpperCase()}
                  </span>
                </div>
                <span className="text-xs text-gray-500">
                  {formatTimestamp(message.timestamp)}
                </span>
              </div>
              <div className="text-gray-200 text-sm whitespace-pre-wrap">
                {message.type === 'suggestion' && (
                  <div className="mb-2 p-2 bg-yellow-900/30 border border-yellow-500/30 rounded">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className="text-yellow-400">💡 Bug Fix Suggestion</span>
                      <span className="text-green-400 font-bold">+{message.points} pts</span>
                    </div>
                  </div>
                )}
                {message.message}
              </div>
            </div>
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Message Input */}
      <div className="p-4 border-t border-gray-700">
        <div className="flex space-x-2">
          <textarea
            value={newMessage}
            onChange={(e) => setNewMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type a message or '/suggest [your fix]' to submit bug fix..."
            className="flex-1 px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
            rows={2}
            maxLength={500}
          />
          <button
            onClick={sendMessage}
            disabled={!newMessage.trim()}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white rounded-lg transition-colors duration-200"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
          </button>
        </div>
        <div className="text-xs text-gray-500 mt-1">
          Press Enter to send • Shift+Enter for new line
        </div>
      </div>
    </div>
  );
};

export default ChatPanel;
