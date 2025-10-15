import React, { useState, useRef } from 'react';
import { MicrophoneIcon, PaperAirplaneIcon } from '@heroicons/react/24/solid';

export function Chat({ messages, onSendMessage }) {
  const [input, setInput] = useState('');
  const [isListening, setIsListening] = useState(false);
  const recognition = useRef(null);

  // Initialize speech recognition
  const initSpeechRecognition = () => {
    if (!recognition.current) {
      recognition.current = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
      recognition.current.continuous = false;
      recognition.current.lang = 'pt-BR';
      
      recognition.current.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setInput(transcript);
        onSendMessage(transcript);
      };
      
      recognition.current.onend = () => {
        setIsListening(false);
      };
    }
  };

  const startListening = () => {
    initSpeechRecognition();
    recognition.current.start();
    setIsListening(true);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim()) {
      onSendMessage(input);
      setInput('');
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg h-[600px] flex flex-col">
      <div className="p-4 border-b">
        <h2 className="text-lg font-semibold">Chat de Análise</h2>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${
              message.type === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-[80%] rounded-lg p-3 ${
                message.type === 'user'
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-100 text-gray-800'
              }`}
            >
              <p>{message.content}</p>
              {message.plotly && message.plotly.x && message.plotly.y && (
                <div className="mt-2">
                  <div className="bg-gray-50 rounded p-2">
                    <span className="text-sm text-gray-500">[Gráfico gerado pela IA]</span>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="p-4 border-t">
        <div className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Faça uma pergunta sobre os dados..."
            className="flex-1 rounded-lg border border-gray-300 p-2"
          />
          <button
            type="button"
            onClick={startListening}
            className={`p-2 rounded-lg ${
              isListening
                ? 'bg-red-500 text-white'
                : 'bg-gray-100 text-gray-600'
            }`}
          >
            <MicrophoneIcon className="h-5 w-5" />
          </button>
          <button
            type="submit"
            className="bg-blue-500 text-white p-2 rounded-lg"
          >
            <PaperAirplaneIcon className="h-5 w-5" />
          </button>
        </div>
      </form>
    </div>
  );
}