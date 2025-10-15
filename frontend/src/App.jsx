import React, { useState, useEffect } from 'react';
import { Chat } from './components/Chat';
import { ProgressBar } from './components/ProgressBar';
import { Dashboard } from './components/Dashboard';
import { FileUpload } from './components/FileUpload';

function App() {
  const [ws, setWs] = useState(null);
  const [progress, setProgress] = useState(0);
  const [dataSummary, setDataSummary] = useState(null);
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    const socket = new WebSocket('ws://localhost:8000/ws');
    
    socket.onopen = () => {
      console.log('WebSocket connected');
      setWs(socket);
    };
    
    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      if (data.type === 'progress') {
        setProgress(data.value);
        if (data.value === 100) {
          fetchDataSummary();
        }
      } else if (data.type === 'answer') {
        setMessages(prev => [...prev, {
          type: 'assistant',
          content: data.data.text,
          visualization: data.data.visualization
        }]);
      }
    };
    
    return () => {
      socket.close();
    };
  }, []);

  const fetchDataSummary = async () => {
    try {
      const response = await fetch('http://localhost:8000/data/summary');
      const data = await response.json();
      setDataSummary(data);
    } catch (error) {
      console.error('Error fetching data summary:', error);
    }
  };
  // Torna disponível globalmente para FileUpload
  window.fetchDataSummary = fetchDataSummary;

  return (
    <div className="min-h-screen bg-gray-100">
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-4xl font-bold text-gray-800 mb-8">
          DataMind Analytics
        </h1>
        
        {/* File Upload Section */}
        <div className="mb-8">
          <FileUpload onProgress={setProgress} />
          {progress > 0 && progress < 100 && (
            <ProgressBar progress={progress} />
          )}
        </div>
        
        {/* Dashboard do Chat */}
        <div className="mb-8">
          {messages.filter(m => m.type === 'assistant' && m.visualization).length > 0 && (
            <div className="bg-white rounded-lg shadow-lg p-6 mb-4">
              <h2 className="text-xl font-semibold mb-4">Dashboard</h2>
              {messages.filter(m => m.type === 'assistant' && m.visualization).map((msg, idx) => (
                <div key={idx} className="mb-6">
                  <p className="mb-2 font-medium">{msg.content}</p>
                  {msg.visualization && msg.visualization.type && (
                    <div className="mb-2">
                      <div className="bg-gray-50 rounded p-2">
                        <span className="text-sm text-gray-500">[Gráfico gerado pela IA]</span>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
        {/* Grid principal: Chat lateral, Tabelas Carregadas abaixo do Dashboard */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Chat Interface */}
          <div className="lg:col-span-1">
            <Chat
              messages={messages}
              onSendMessage={(text) => {
                if (ws) {
                  ws.send(JSON.stringify({
                    type: 'query',
                    text
                  }));
                  setMessages(prev => [...prev, {
                    type: 'user',
                    content: text
                  }]);
                }
              }}
            />
          </div>
          {/* Tabelas Carregadas */}
          <div className="lg:col-span-3">
            <Dashboard dataSummary={dataSummary} />
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;