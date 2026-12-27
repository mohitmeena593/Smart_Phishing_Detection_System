import React from 'react';
import { Shield, Cpu, Settings as SettingsIcon } from 'lucide-react';

interface Props {
  isOnline: boolean;
  aiStatus: {
    running: boolean;
    activeModel: string;
  };
  onOpenSettings: () => void;
}

export const CyberHeader: React.FC<Props> = ({ isOnline, aiStatus, onOpenSettings }) => {
  return (
    <header className="cyber-header">
      <div className="cyber-logo">
        <div className="cyber-logo-emblem">
          <Shield size={21} className="text-cyan" />
        </div>
        <div className="cyber-logo-stack">
          <span className="cyber-logo-title">SMART PHISHING DETECTION</span>
          <span className="cyber-logo-tagline">MULTI-LAYER SOC INVESTIGATION HUB // 6-LAYER ENGINE</span>
        </div>
      </div>

      <div className="header-status-group">
        <div className="status-indicator" title={isOnline ? 'Connected to local FastAPI backend' : 'Backend offline or reconnecting'}>
          <div className={`pulse-dot ${isOnline ? '' : 'offline'}`} />
          <span>{isOnline ? 'BACKEND ONLINE' : 'DISCONNECTED'}</span>
        </div>

        <div
          className={`header-ai-pill ${aiStatus.running ? 'online' : 'heuristic'}`}
          title={aiStatus.running ? `Local AI Online (${aiStatus.activeModel})` : 'Ollama Offline - Using 5-Layer Deterministic Engine'}
        >
          <Cpu size={13} />
          <span>{aiStatus.running ? aiStatus.activeModel.toUpperCase() : 'HEURISTIC MODE'}</span>
        </div>

        <button
          onClick={onOpenSettings}
          className="header-icon-btn"
          title="System & AI Settings"
          aria-label="System & AI Settings"
        >
          <SettingsIcon size={16} />
        </button>
      </div>
    </header>
  );
};
