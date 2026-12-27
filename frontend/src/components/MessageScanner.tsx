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
      addLog('ERROR: Message content is empty. Paste an SMS or messaging chat text.', 'error');
      return;
    }

    setLoading(true);
    setResult(null);
    addLog('Initiating Natural Language & Social Engineering inspection protocol...');
    addLog('Scanning for urgency coercion, OTP theft triggers, and banking bait patterns...', 'info');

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
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <MessageSquare size={16} className="text-cyan" />
          <span>Message Stream (SMS / WhatsApp / Telegram)</span>
        </div>
        <span className="label-counter">{content.length} CHARS</span>
      </div>

      <textarea
        className="stream-textarea"
        placeholder="Paste suspicious SMS, WhatsApp message, or chat text here (e.g. 'Dear customer, your bank account has been suspended. Update KYC now at http://bit.ly/fake-bank')..."
        value={content}
        onChange={(e) => setContent(e.target.value)}
        disabled={loading}
      />

      <div className="preset-row">
        <span className="preset-label">TRY SAMPLE:</span>
        <button
          type="button"
          className="preset-chip"
          disabled={loading}
          onClick={() => {
            setContent('URGENT: Your bank account will be suspended. Share your OTP immediately to verify: http://example.com/login');
            setSenderInfo('+919876543210');
          }}
        >
          OTP Theft SMS
        </button>
        <button
          type="button"
          className="preset-chip"
          disabled={loading}
          onClick={() => {
            setContent('Electricity will be disconnected tonight. Pay bill immediately via UPI scam-pay@ybl or call 9876543210.');
            setSenderInfo('');
          }}
        >
          Utility &amp; UPI Scam
        </button>
        <button
          type="button"
          className="preset-chip"
          disabled={loading}
          onClick={() => {
            setContent('Meeting scheduled for tomorrow at 10 AM in conference room B.');
            setSenderInfo('');
          }}
        >
          Safe Message
        </button>
      </div>

      <div style={{ marginTop: '12px' }}>
        <label className="label-row" style={{ marginBottom: '6px' }}>
          <span>Sender Identifier (Optional)</span>
        </label>
        <input
          type="text"
          className="soc-input"
          placeholder="e.g. +91 9876543210, 'HDFC-ALERT', or '@TelegramHandle'"
          value={senderInfo}
          onChange={(e) => setSenderInfo(e.target.value)}
          disabled={loading}
        />
      </div>

      <div className="btn-group">
        <button
          className="cyber-btn btn-primary-blue"
          onClick={handleScan}
          disabled={loading || !content.trim()}
        >
          <MessageSquare size={16} />
          <span>{loading ? 'ANALYZING MESSAGE...' : 'SCAN MESSAGE'}</span>
        </button>

        <button
          className="cyber-btn btn-accent-red"
          onClick={handleClear}
          disabled={loading || !content}
        >
          <RotateCcw size={16} />
          <span>CLEAR INPUT</span>
        </button>
      </div>

      {/* Embedded Safe Link Preview */}
      {result?.extracted_urls && result.extracted_urls.length > 0 && (
        <div className="soc-panel" style={{ marginTop: '18px' }}>
          <div className="soc-panel-header">
            <div className="soc-panel-title">
              <LinkIcon size={15} className="text-cyan" />
              <span>EXTRACTED LINK PREVIEWS ({result.extracted_urls.length})</span>
            </div>
            <span className="soc-pill soc-pill-info">SAFE PREVIEW - NO EXECUTION</span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {result.extracted_urls.map((u, i) => (
              <div
                key={i}
                style={{
                  background: 'var(--soc-bg-surface)',
                  border: `1px solid ${u.suspicious ? 'rgba(239, 68, 68, 0.4)' : 'var(--soc-border-subtle)'}`,
                  borderRadius: '6px',
                  padding: '10px 14px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '8px'
                }}
              >
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '12.5px', color: u.suspicious ? '#fca5a5' : 'var(--soc-text-primary)', wordBreak: 'break-all' }}>
                  {u.url}
                </div>
                <span
                  style={{
                    fontFamily: 'var(--font-mono)',
                    fontSize: '11px',
                    fontWeight: 700,
                    padding: '2px 8px',
                    borderRadius: '4px',
                    background: u.suspicious ? 'rgba(239, 68, 68, 0.2)' : 'rgba(16, 185, 129, 0.2)',
                    color: u.suspicious ? '#f87171' : '#34d399'
                  }}
                >
                  {u.suspicious ? 'FLAGGED AS SUSPICIOUS' : 'NO OBVIOUS ANOMALIES'}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Cyber Console */}
      <CyberConsole logs={logs} />

      {/* Scan Results */}
      {result && <ScanResults result={result} />}
    </div>
  );
};
