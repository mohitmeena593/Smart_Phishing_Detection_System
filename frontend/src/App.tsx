import { useState, useEffect } from 'react';
import { Globe, MessageSquare, Mail, History } from 'lucide-react';
import { CyberHeader } from './components/CyberHeader';
import { CyberFooter } from './components/CyberFooter';
import { UrlScanner } from './components/UrlScanner';
import { MessageScanner } from './components/MessageScanner';
import { EmailAnalyzer } from './components/EmailAnalyzer';
import { ScanHistory } from './components/ScanHistory';
import { SettingsModal } from './components/SettingsModal';
import type { LogEntry } from './components/CyberConsole';
import { getHealth } from './services/api';

export function App() {
  const [activeTab, setActiveTab] = useState<'url' | 'message' | 'email' | 'history'>('url');
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isOnline, setIsOnline] = useState(false);
  const [aiStatus, setAiStatus] = useState({
    running: false,
    activeModel: 'llama3.2:3b'
  });

  const [logs, setLogs] = useState<LogEntry[]>([
    {
      id: 'init-1',
      time: new Date().toLocaleTimeString(),
      text: 'System initialized...',
      type: 'normal'
    },
    {
      id: 'init-2',
      time: new Date().toLocaleTimeString(),
      text: 'Waiting for input...',
      type: 'normal'
    }
  ]);

  const addLog = (text: string, type: 'normal' | 'info' | 'success' | 'error' = 'normal') => {
    const newEntry: LogEntry = {
      id: `${Date.now()}-${Math.random().toString(36).substr(2, 4)}`,
      time: new Date().toLocaleTimeString(),
      text,
      type
    };
    setLogs((prev) => [...prev.slice(-30), newEntry]);
  };

  // Check backend health periodically
  const checkSystemHealth = async () => {
    try {
      const health = await getHealth();
      setIsOnline(health.database_connected);
      setAiStatus({
        running: health.ollama_available,
        activeModel: health.active_ai_model
      });
    } catch {
      setIsOnline(false);
      setAiStatus((prev) => ({ ...prev, running: false }));
    }
  };

  useEffect(() => {
    checkSystemHealth();
    const timer = setInterval(checkSystemHealth, 15000);
    return () => clearInterval(timer);
  }, []);

  return (
    <>
      {/* Background Matrix Effect */}
      <div className="bg-code">
        {Array.from({ length: 40 })
          .map(
            () =>
              '01X@#$%&<>[]{} ' +
              Math.random().toString(36).substring(2, 15) +
              ' 010101 SECURE_STREAM_TOKEN_PHISH_DETECTOR ' +
              Math.random().toString(36).substring(2, 15)
          )
          .join('\n')}
      </div>

      <div className="cyber-window">
        {/* Header */}
        <CyberHeader
          isOnline={isOnline}
          aiStatus={aiStatus}
          onOpenSettings={() => setIsSettingsOpen(true)}
        />

        {/* Navigation Tabs */}
        <div className="cyber-nav">
          <button
            className={`nav-tab ${activeTab === 'url' ? 'active' : ''}`}
            onClick={() => setActiveTab('url')}
          >
            <Globe size={16} />
            <span>URL SCANNER</span>
          </button>

          <button
            className={`nav-tab ${activeTab === 'message' ? 'active' : ''}`}
            onClick={() => setActiveTab('message')}
          >
            <MessageSquare size={16} />
            <span>MESSAGE SCANNER</span>
          </button>

          <button
            className={`nav-tab ${activeTab === 'email' ? 'active' : ''}`}
            onClick={() => setActiveTab('email')}
          >
            <Mail size={16} />
            <span>EMAIL ANALYZER</span>
          </button>

          <button
            className={`nav-tab ${activeTab === 'history' ? 'active' : ''}`}
            onClick={() => setActiveTab('history')}
          >
            <History size={16} />
            <span>SCAN HISTORY</span>
          </button>
        </div>

        {/* Active Tab View */}
        {activeTab === 'url' && (
          <UrlScanner addLog={addLog} logs={logs} onScanComplete={checkSystemHealth} />
        )}
        {activeTab === 'message' && (
          <MessageScanner addLog={addLog} logs={logs} onScanComplete={checkSystemHealth} />
        )}
        {activeTab === 'email' && (
          <EmailAnalyzer addLog={addLog} logs={logs} onScanComplete={checkSystemHealth} />
        )}
        {activeTab === 'history' && (
          <ScanHistory addLog={addLog} />
        )}

        {/* Branding Footer */}
        <CyberFooter verifiedConnection={isOnline} />
      </div>

      {/* Settings Modal */}
      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        addLog={addLog}
      />
    </>
  );
}

export default App;
