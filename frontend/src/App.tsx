import { useState, useEffect } from 'react';
import { LayoutDashboard, Globe, MessageSquare, Mail, History } from 'lucide-react';
import { CyberHeader } from './components/CyberHeader';
import { CyberFooter } from './components/CyberFooter';
import { Dashboard } from './components/Dashboard';
import { UrlScanner } from './components/UrlScanner';
import { MessageScanner } from './components/MessageScanner';
import { EmailAnalyzer } from './components/EmailAnalyzer';
import { ScanHistory } from './components/ScanHistory';
import { SettingsModal } from './components/SettingsModal';
import type { LogEntry } from './components/CyberConsole';
import { getHealth } from './services/api';

export function App() {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'url' | 'message' | 'email' | 'history'>('dashboard');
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
      text: 'SOC detection engine initialized. Security protocols ready.',
      type: 'info'
    },
    {
      id: 'init-2',
      time: new Date().toLocaleTimeString(),
      text: 'Ready for URL, message, or email payload inspection.',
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
      <div className="cyber-window">
        {/* Header */}
        <CyberHeader
          isOnline={isOnline}
          aiStatus={aiStatus}
          onOpenSettings={() => setIsSettingsOpen(true)}
        />

        {/* Navigation Tabs */}
        <nav className="cyber-nav" aria-label="Investigation Vector Navigation">
          <button
            className={`nav-tab ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <LayoutDashboard size={15} />
            <span>SOC DASHBOARD</span>
          </button>

          <button
            className={`nav-tab ${activeTab === 'url' ? 'active' : ''}`}
            onClick={() => setActiveTab('url')}
          >
            <Globe size={15} />
            <span>URL SCANNER</span>
          </button>

          <button
            className={`nav-tab ${activeTab === 'message' ? 'active' : ''}`}
            onClick={() => setActiveTab('message')}
          >
            <MessageSquare size={15} />
            <span>MESSAGE SCANNER</span>
          </button>

          <button
            className={`nav-tab ${activeTab === 'email' ? 'active' : ''}`}
            onClick={() => setActiveTab('email')}
          >
            <Mail size={15} />
            <span>EMAIL ANALYZER</span>
          </button>

          <button
            className={`nav-tab ${activeTab === 'history' ? 'active' : ''}`}
            onClick={() => setActiveTab('history')}
          >
            <History size={15} />
            <span>AUDIT HISTORY</span>
          </button>
        </nav>

        {/* Active Tab View */}
        {activeTab === 'dashboard' && (
          <Dashboard
            onNavigate={(tab) => setActiveTab(tab)}
            isOnline={isOnline}
            aiStatus={aiStatus}
          />
        )}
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
