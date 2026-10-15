import React, { useState, useEffect } from 'react';
import { X, Cpu, Terminal } from 'lucide-react';
import { getSettings, updateSettings } from '../services/api';
import type { SystemSettings } from '../types';

interface Props {
  isOpen: boolean;
  onClose: () => void;
  addLog: (text: string, type?: 'normal' | 'info' | 'success' | 'error') => void;
}

export const SettingsModal: React.FC<Props> = ({ isOpen, onClose, addLog }) => {
  const [settings, setSettings] = useState<SystemSettings | null>(null);
  const [selectedModel, setSelectedModel] = useState('llama3.2:3b');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (isOpen) {
      getSettings().then((s) => {
        setSettings(s);
        setSelectedModel(s.active_ollama_model);
      }).catch((e) => addLog(`Failed to load settings: ${e.message}`, 'error'));
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleSave = async () => {
    setSaving(true);
    try {
      await updateSettings({
        ollama_model: selectedModel
      });
      addLog(`Settings updated: Active LLM model set to '${selectedModel}'`, 'success');
      onClose();
    } catch (err: any) {
      addLog(`Failed to update settings: ${err.message}`, 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #e2e8f0', paddingBottom: '12px', marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontFamily: 'var(--font-cyber)', fontSize: '16px', fontWeight: 700, color: '#00a2ff' }}>
            <Cpu size={20} />
            <span>AI ENGINE & SYSTEM CONFIGURATION</span>
          </div>
          <button onClick={onClose} style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#64748b' }}>
            <X size={20} />
          </button>
        </div>

        {/* Ollama Status */}
        <div style={{ background: '#f8fafc', border: '1px solid #cbd5e1', borderRadius: '8px', padding: '14px', marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontFamily: 'var(--font-cyber)', fontSize: '13px', fontWeight: 700, color: '#0f172a' }}>
              LOCAL OLLAMA SERVER STATUS
            </span>
            <span
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '11px',
                fontWeight: 700,
                padding: '2px 8px',
                borderRadius: '4px',
                background: settings?.ollama_running ? '#dcfce7' : '#fee2e2',
                color: settings?.ollama_running ? '#15803d' : '#b91c1c'
              }}
            >
              {settings?.ollama_running ? 'RUNNING ON 11434' : 'OFFLINE / UNREACHABLE'}
            </span>
          </div>
          <div style={{ fontSize: '12px', color: '#475569', marginTop: '6px' }}>
            Endpoint: <code>{settings?.ollama_base_url || 'http://127.0.0.1:11434'}</code>
          </div>
        </div>

        {/* Model Selection */}
        <div style={{ marginBottom: '16px' }}>
          <label style={{ display: 'block', fontFamily: 'var(--font-cyber)', fontSize: '12px', fontWeight: 700, color: '#0f172a', marginBottom: '6px' }}>
            PRIMARY LOCAL LLM MODEL
          </label>
          <select
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
            style={{ width: '100%', padding: '10px 12px', background: '#f0f4f8', border: '1.5px solid #cbd5e1', borderRadius: '6px', fontFamily: 'var(--font-mono)', fontSize: '13px' }}
          >
            <option value="llama3.2:3b">Llama 3.2 3B (Preferred - Fast, Low RAM, High Quality)</option>
            <option value="phi3:mini">Phi-3 Mini (Alternative - Compact, 3.8B)</option>
          </select>
        </div>

        {/* Ollama CLI Setup Instructions */}
        <div style={{ background: '#1a1a2e', color: '#38bdf8', borderRadius: '8px', padding: '14px', fontFamily: 'var(--font-mono)', fontSize: '12px', marginBottom: '18px' }}>
          <div style={{ color: '#00ff66', fontWeight: 700, marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Terminal size={14} />
            <span>HOW TO ACTIVATE LOCAL AI VIA OLLAMA:</span>
          </div>
          <div style={{ color: '#94a3b8', marginBottom: '4px' }}>1. Install Ollama from: <strong>https://ollama.ai</strong></div>
          <div style={{ color: '#94a3b8', marginBottom: '4px' }}>2. Pull your chosen model in terminal:</div>
          <div style={{ background: '#0f172a', color: '#00ff66', padding: '6px 8px', borderRadius: '4px', margin: '4px 0' }}>
            ollama pull llama3.2:3b
          </div>
          <div style={{ color: '#94a3b8', margin: '4px 0' }}>Or for alternative:</div>
          <div style={{ background: '#0f172a', color: '#00ff66', padding: '6px 8px', borderRadius: '4px' }}>
            ollama pull phi3:mini
          </div>
          <div style={{ color: '#94a3b8', marginTop: '6px', fontSize: '11px' }}>
            * Note: If Ollama is offline, the system seamlessly operates via the 5-layer deterministic security engine.
          </div>
        </div>

        {/* Buttons */}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
          <button
            onClick={onClose}
            className="cyber-btn"
            style={{ background: '#e2e8f0', color: '#334155', padding: '10px 18px', fontSize: '12px' }}
          >
            CANCEL
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className="cyber-btn btn-primary-blue"
            style={{ padding: '10px 22px', fontSize: '12px' }}
          >
            {saving ? 'SAVING...' : 'SAVE SETTINGS'}
          </button>
        </div>
      </div>
    </div>
  );
};
