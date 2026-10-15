import React, { useState } from 'react';
import { MessageSquare, RotateCcw, Link as LinkIcon } from 'lucide-react';
import { CyberConsole } from './CyberConsole';
import type { LogEntry } from './CyberConsole';
import { ScanResults } from './ScanResults';
import { scanMessage } from '../services/api';
import type { ScanResponse } from '../types';

interface Props {
  addLog: (text: string, type?: 'normal' | 'info' | 'success' | 'error') => void;
  logs: LogEntry[];
  onScanComplete: () => void;
}

export const MessageScanner: React.FC<Props> = ({ addLog, logs, onScanComplete }) => {
  const [content, setContent] = useState('');
  const [senderInfo, setSenderInfo] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScanResponse | null>(null);

  const handleClear = () => {
    setContent('');
    setSenderInfo('');
    setResult(null);
    addLog('Message input buffer cleared.', 'info');
  };

  const handleScan = async () => {
    const trimmed = content.trim();
    if (!trimmed) {
      addLog('ERROR: Message text is empty! Paste an SMS or WhatsApp message.', 'error');
      return;
    }

    setLoading(true);
    setResult(null);
    addLog('Initiating Natural Language & Social Engineering inspection protocol...');
    addLog('Extracting embedded URLs without executing or loading links...', 'info');
    addLog('Scanning for urgency coercion, OTP theft, and financial bait patterns...', 'info');

    try {
      const resp = await scanMessage(trimmed, senderInfo.trim() || undefined);
      setResult(resp);

      addLog(`Analysis complete. Risk: ${resp.risk_level} (${resp.risk_score}/100)`, 'success');
      if (resp.extracted_urls && resp.extracted_urls.length > 0) {
        addLog(`Extracted ${resp.extracted_urls.length} link(s) for independent inspection.`, 'info');
      }
      onScanComplete();
    } catch (err: any) {
      addLog(`ERROR: ${err.message || 'Message scan failed'}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="content">
      <div className="label-row">
        <span>Message Payload Stream (SMS / WhatsApp)</span>
        <span>{content.length} CHARACTERS</span>
      </div>

      <textarea
        className="stream-textarea"
        placeholder="Paste suspicious SMS, WhatsApp message, or chat text here..."
        value={content}
        onChange={(e) => setContent(e.target.value)}
        disabled={loading}
      />

      <div style={{ marginTop: '12px' }}>
        <input
          type="text"
          placeholder="Sender info (optional phone number or handle, e.g. +91 9876543210 or 'BankAlert')"
          value={senderInfo}
          onChange={(e) => setSenderInfo(e.target.value)}
          disabled={loading}
          style={{
            width: '100%',
            padding: '10px 14px',
            background: '#f0f4f8',
            border: '1.5px solid #cbd5e1',
            borderRadius: '6px',
            fontFamily: 'var(--font-mono)',
            fontSize: '13px'
          }}
        />
      </div>

      <div className="btn-group">
        <button
          className="cyber-btn btn-primary-blue"
          onClick={handleScan}
          disabled={loading || !content.trim()}
        >
          <MessageSquare size={18} />
          {loading ? 'ANALYZING MESSAGE...' : 'SCAN MESSAGE'}
        </button>

        <button
          className="cyber-btn btn-accent-red"
          onClick={handleClear}
          disabled={loading || !content}
        >
          <RotateCcw size={18} />
          CLEAR TEXT
        </button>
      </div>

      {/* Cyber Console */}
      <CyberConsole logs={logs} />

      {/* Extracted URLs Preview (Protected) */}
      {result?.extracted_urls && result.extracted_urls.length > 0 && (
        <div style={{ marginTop: '16px', background: '#ffffff', border: '1px solid #e2e8f0', borderRadius: '8px', padding: '14px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontFamily: 'var(--font-cyber)', fontSize: '13px', fontWeight: 700, color: '#0f172a' }}>
            <LinkIcon size={16} color="#00a2ff" />
            <span>EXTRACTED LINKS (SAFE PREVIEW - NO AUTO-LOAD)</span>
          </div>
          <div style={{ marginTop: '8px', display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {result.extracted_urls.map((link, idx) => (
              <div key={idx} style={{ fontFamily: 'var(--font-mono)', fontSize: '12px', background: '#f8fafc', padding: '6px 10px', borderRadius: '4px', display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ color: '#0f172a' }}>{link.url}</span>
                <span style={{ color: link.suspicious ? '#dc2626' : '#16a34a', fontWeight: 700 }}>
                  {link.suspicious ? 'FLAGGED' : 'CLEAN'}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Results */}
      {result && <ScanResults result={result} />}
    </div>
  );
};
