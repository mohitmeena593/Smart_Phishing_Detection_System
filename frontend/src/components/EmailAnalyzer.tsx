import React, { useState } from 'react';
import { Mail, RotateCcw, ShieldAlert, Key } from 'lucide-react';
import { CyberConsole } from './CyberConsole';
import type { LogEntry } from './CyberConsole';
import { ScanResults } from './ScanResults';
import { scanEmail } from '../services/api';
import type { ScanResponse } from '../types';

interface Props {
  addLog: (text: string, type?: 'normal' | 'info' | 'success' | 'error') => void;
  logs: LogEntry[];
  onScanComplete: () => void;
}

export const EmailAnalyzer: React.FC<Props> = ({ addLog, logs, onScanComplete }) => {
  const [subject, setSubject] = useState('');
  const [sender, setSender] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [replyTo, setReplyTo] = useState('');
  const [body, setBody] = useState('');
  const [rawHeaders, setRawHeaders] = useState('');
  const [showHeaders, setShowHeaders] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScanResponse | null>(null);

  const handleClear = () => {
    setSubject('');
    setSender('');
    setDisplayName('');
    setReplyTo('');
    setBody('');
    setRawHeaders('');
    setResult(null);
    addLog('Email form fields reset.', 'info');
  };

  const handleScan = async () => {
    if (!subject.trim() || !sender.trim() || !body.trim()) {
      addLog('ERROR: Subject, Sender, and Email Body are mandatory fields.', 'error');
      return;
    }

    setLoading(true);
    setResult(null);
    addLog(`Initiating Email Authentication & Spoofing Inspection for: ${sender}`);
    addLog('Checking for display-name impersonation against corporate entities...', 'info');
    addLog('Checking Reply-To routing alignment and dangerous attachment references...', 'info');

    try {
      const resp = await scanEmail({
        subject: subject.trim(),
        sender: sender.trim(),
        display_name: displayName.trim() || undefined,
        reply_to: replyTo.trim() || undefined,
        body: body.trim(),
        raw_headers: rawHeaders.trim() || undefined
      });
      setResult(resp);

      addLog(`Email scan completed. Verdict: ${resp.verdict} (Score: ${resp.risk_score}/100)`, 'success');
      onScanComplete();
    } catch (err: any) {
      addLog(`ERROR: ${err.message || 'Email analysis failed'}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="content">
      {/* Privacy Warning Notice */}
      <div
        style={{
          background: '#fef3c7',
          border: '1px solid #f59e0b',
          borderRadius: '8px',
          padding: '12px 16px',
          marginBottom: '18px',
          fontSize: '12px',
          color: '#92400e',
          display: 'flex',
          alignItems: 'center',
          gap: '10px'
        }}
      >
        <ShieldAlert size={20} color="#b45309" style={{ flexShrink: 0 }} />
        <div>
          <strong>Privacy Notice:</strong> Do not paste private corporate credentials or confidential personal data.
          All content is analyzed locally and masked in database records.
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '12px', marginBottom: '12px' }}>
        <div>
          <label className="label-row" style={{ marginBottom: '4px' }}>Sender Email Address *</label>
          <input
            type="email"
            placeholder="e.g. security-update@company.com"
            value={sender}
            onChange={(e) => setSender(e.target.value)}
            disabled={loading}
            style={{ width: '100%', padding: '10px 12px', background: '#f0f4f8', border: '1.5px solid #cbd5e1', borderRadius: '6px', fontFamily: 'var(--font-mono)', fontSize: '13px' }}
          />
        </div>

        <div>
          <label className="label-row" style={{ marginBottom: '4px' }}>Display Name (Optional)</label>
          <input
            type="text"
            placeholder="e.g. PayPal Security Team"
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            disabled={loading}
            style={{ width: '100%', padding: '10px 12px', background: '#f0f4f8', border: '1.5px solid #cbd5e1', borderRadius: '6px', fontFamily: 'var(--font-mono)', fontSize: '13px' }}
          />
        </div>

        <div>
          <label className="label-row" style={{ marginBottom: '4px' }}>Reply-To Address (Optional)</label>
          <input
            type="email"
            placeholder="e.g. attacker-mailbox@proton.me"
            value={replyTo}
            onChange={(e) => setReplyTo(e.target.value)}
            disabled={loading}
            style={{ width: '100%', padding: '10px 12px', background: '#f0f4f8', border: '1.5px solid #cbd5e1', borderRadius: '6px', fontFamily: 'var(--font-mono)', fontSize: '13px' }}
          />
        </div>
      </div>

      <div style={{ marginBottom: '12px' }}>
        <label className="label-row" style={{ marginBottom: '4px' }}>Email Subject Line *</label>
        <input
          type="text"
          placeholder="e.g. URGENT: Action required on your account"
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
          disabled={loading}
          style={{ width: '100%', padding: '10px 12px', background: '#f0f4f8', border: '1.5px solid #cbd5e1', borderRadius: '6px', fontFamily: 'var(--font-mono)', fontSize: '13px' }}
        />
      </div>

      <div className="label-row">
        <span>Email Body Stream *</span>
        <span>{body.length} CHARACTERS</span>
      </div>

      <textarea
        className="stream-textarea"
        placeholder="Paste full email body content here..."
        value={body}
        onChange={(e) => setBody(e.target.value)}
        disabled={loading}
        style={{ height: '160px' }}
      />

      <div style={{ marginTop: '10px' }}>
        <button
          type="button"
          onClick={() => setShowHeaders(!showHeaders)}
          style={{ background: 'transparent', border: 'none', color: '#00a2ff', cursor: 'pointer', fontFamily: 'var(--font-mono)', fontSize: '12px', display: 'flex', alignItems: 'center', gap: '4px' }}
        >
          <Key size={14} />
          {showHeaders ? 'Hide Raw Email Headers [-]' : 'Attach Raw Email Headers for SPF/DKIM/DMARC Analysis [+]'}
        </button>

        {showHeaders && (
          <textarea
            className="stream-textarea"
            placeholder="Paste raw email headers (Received-SPF, Authentication-Results, etc.)..."
            value={rawHeaders}
            onChange={(e) => setRawHeaders(e.target.value)}
            disabled={loading}
            style={{ height: '100px', marginTop: '8px', fontSize: '12px' }}
          />
        )}
      </div>

      <div className="btn-group">
        <button
          className="cyber-btn btn-primary-blue"
          onClick={handleScan}
          disabled={loading || !subject.trim() || !sender.trim() || !body.trim()}
        >
          <Mail size={18} />
          {loading ? 'ANALYZING EMAIL...' : 'ANALYZE EMAIL'}
        </button>

        <button
          className="cyber-btn btn-accent-red"
          onClick={handleClear}
          disabled={loading || (!subject && !sender && !body)}
        >
          <RotateCcw size={18} />
          CLEAR EMAIL
        </button>
      </div>

      {/* Cyber Console */}
      <CyberConsole logs={logs} />

      {/* Results */}
      {result && <ScanResults result={result} />}
    </div>
  );
};
