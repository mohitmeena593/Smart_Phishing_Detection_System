import React, { useState, useEffect } from 'react';
import { X, Cpu, Terminal, ShieldCheck } from 'lucide-react';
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
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--soc-border)', paddingBottom: '12px', marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Cpu size={18} className="text-cyan" />
            <span style={{ fontFamily: 'var(--font-heading)', fontSize: '15px', fontWeight: 700, color: 'var(--soc-text-primary)' }}>
              AI ENGINE & SOC CONFIGURATION
            </span>
          </div>
          <button onClick={onClose} className="header-icon-btn" aria-label="Close Settings">
            <X size={16} />
          </button>
        </div>

        {/* Ollama Status */}
        <div style={{ background: 'var(--soc-bg-inset)', border: '1px solid var(--soc-border)', borderRadius: '8px', padding: '14px', marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontFamily: 'var(--font-heading)', fontSize: '12.5px', fontWeight: 600, color: 'var(--soc-text-primary)' }}>
              LOCAL OLLAMA INFERENCE SERVER
            </span>
            <span
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '11px',
                fontWeight: 700,
                padding: '2px 8px',
                borderRadius: '4px',
                background: settings?.ollama_running ? 'rgba(16, 185, 129, 0.2)' : 'rgba(245, 158, 11, 0.2)',
                color: settings?.ollama_running ? '#34d399' : '#fbbf24'
              }}
            >
              {settings?.ollama_running ? 'RUNNING ON 11434' : 'OFFLINE / UNREACHABLE'}
            </span>
          </div>
          <div style={{ fontSize: '12px', color: 'var(--soc-text-muted)', marginTop: '6px', fontFamily: 'var(--font-mono)' }}>
            Endpoint: {settings?.ollama_base_url || 'http://127.0.0.1:11434'}
          </div>
        </div>

        {/* Model Selection */}
        <div style={{ marginBottom: '16px' }}>
          <label style={{ display: 'block', fontFamily: 'var(--font-heading)', fontSize: '12px', fontWeight: 600, color: 'var(--soc-text-primary)', marginBottom: '6px' }}>
            PRIMARY LOCAL LLM MODEL
          </label>
          <select
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
            className="soc-select"
            style={{ width: '100%', padding: '10px 12px' }}
          >
            <option value="llama3.2:3b">Llama 3.2 3B (Recommended - Fast, ~2.5GB RAM, High Reasoning)</option>
            <option value="phi3:mini">Phi-3 Mini (Alternative - Compact 3.8B parameters)</option>
          </select>
        </div>

        {/* Terminal Setup Instructions */}
        <div style={{ background: 'var(--soc-bg-inset)', border: '1px solid var(--soc-border)', borderRadius: '8px', padding: '14px', fontFamily: 'var(--font-mono)', fontSize: '12px', marginBottom: '18px' }}>
          <div style={{ color: 'var(--soc-cyan)', fontWeight: 600, marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Terminal size={14} />
            <span>HOW TO PULL LOCAL MODEL VIA OLLAMA:</span>
          </div>
          <div style={{ color: 'var(--soc-text-secondary)', marginBottom: '4px' }}>1. Download Ollama from <strong>https://ollama.ai</strong></div>
          <div style={{ color: 'var(--soc-text-secondary)', marginBottom: '4px' }}>2. Execute pull command in terminal:</div>
          <div style={{ background: '#070d1e', color: '#34d399', padding: '8px 10px', borderRadius: '4px', margin: '6px 0', border: '1px solid rgba(0, 210, 255, 0.15)' }}>
            ollama pull llama3.2:3b
          </div>
          <div style={{ color: 'var(--soc-text-muted)', marginTop: '8px', fontSize: '11px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <ShieldCheck size={13} className="text-low" />
            <span>If Ollama is not running, the system automatically uses the 5-layer deterministic security engine.</span>
          </div>
        </div>

        {/* Modal Buttons */}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
          <button
            onClick={onClose}
            className="cyber-btn btn-accent-red"
            style={{ flex: 'none', padding: '8px 16px' }}
          >
            CANCEL
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className="cyber-btn btn-primary-blue"
            style={{ flex: 'none', padding: '8px 20px' }}
          >
            {saving ? 'SAVING...' : 'APPLY SETTINGS'}
          </button>
        </div>
      </div>
    </div>
  );
};
