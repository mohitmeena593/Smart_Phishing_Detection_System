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
    <div className="cyber-header">
      <div className="cyber-logo">
        <Shield size={24} color="#ffffff" style={{ filter: 'drop-shadow(0 0 6px rgba(255,255,255,0.6))' }} />
        <span>CYBER</span>TOOL
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '18px' }}>
        <div className="status-indicator">
          <div className={`pulse-dot ${isOnline ? '' : 'offline'}`} />
          {isOnline ? 'SYSTEM ONLINE' : 'CONNECTING...'}
        </div>

        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            fontSize: '11px',
            fontFamily: 'var(--font-mono)',
            background: 'rgba(0, 0, 0, 0.25)',
            padding: '4px 10px',
            borderRadius: '4px',
            color: aiStatus.running ? '#00ff66' : '#ffd166',
            letterSpacing: '0.5px'
          }}
          title={aiStatus.running ? `Local AI Online (${aiStatus.activeModel})` : 'Ollama Offline - Using Heuristic Engine'}
        >
          <Cpu size={14} />
          {aiStatus.running ? aiStatus.activeModel.toUpperCase() : 'HEURISTIC ENGINE'}
        </div>

        <button
          onClick={onOpenSettings}
          style={{
            background: 'transparent',
            border: 'none',
            color: '#ffffff',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            padding: '4px'
          }}
          title="System Settings"
          aria-label="System Settings"
        >
          <SettingsIcon size={18} />
        </button>
      </div>
    </div>
  );
};
