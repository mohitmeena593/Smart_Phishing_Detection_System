import React, { useState } from 'react';
import { Mail, RotateCcw, ShieldAlert, FileText, ChevronDown, ChevronUp } from 'lucide-react';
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
    addLog('Email form fields cleared.', 'info');
  };

  const handleScan = async () => {
    if (!subject.trim() || !sender.trim() || !body.trim()) {
      addLog('ERROR: Subject, Sender Email, and Email Body are mandatory fields.', 'error');
      return;
    }

    setLoading(true);
    setResult(null);
    addLog(`Initiating Email Authentication & Spoofing Inspection for: ${sender}`);
    addLog('Auditing display-name impersonation against executive/corporate brands...', 'info');
    addLog('Analyzing Reply-To routing alignment and hidden phishing triggers...', 'info');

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

      addLog(`Email scan complete. Verdict: ${resp.verdict} (Score: ${resp.risk_score}/100)`, 'success');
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
          background: 'rgba(245, 158, 11, 0.12)',
          border: '1px solid rgba(245, 158, 11, 0.3)',
          borderRadius: '8px',
          padding: '12px 16px',
          marginBottom: '14px',
          fontSize: '12.5px',
          color: '#fde047',
          display: 'flex',
          alignItems: 'center',
          gap: '12px'
        }}
      >
        <ShieldAlert size={20} color="#fbbf24" style={{ flexShrink: 0 }} />
        <div>
          <strong>Privacy Assurance:</strong> Do not paste confidential corporate passwords or private banking OTPs.
          Analysis runs locally inside your container/runtime; scan logs in the database are automatically masked.
        </div>
      </div>

      <div className="preset-row" style={{ marginTop: 0, marginBottom: '16px' }}>
        <span className="preset-label">TRY SAMPLE:</span>
        <button
          type="button"
          className="preset-chip"
          disabled={loading}
          onClick={() => {
            setSender('security@bank-example.com');
            setDisplayName('PayPal Support');
            setReplyTo('attacker-inbox@proton.me');
            setSubject('URGENT: Your Account Access Will Be Suspended');
            setBody('Dear customer, unusual activity was detected. Verify your account immediately at http://account-security.login.verify-now.example.com/confirm to prevent suspension.');
            setRawHeaders('');
          }}
        >
          Spoofed Account Alert
        </button>
        <button
          type="button"
          className="preset-chip"
          disabled={loading}
          onClick={() => {
            setSender('colleague@company.com');
            setDisplayName('Team Coordinator');
            setReplyTo('');
            setSubject('Tomorrow meeting agenda');
            setBody('Hi team, please review the agenda notes before tomorrow morning at http://intranet.company.com/schedule.');
            setRawHeaders('');
          }}
        >
          Harmless Work Email
        </button>
      </div>

      {/* Sender, Display Name, Reply-To Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '12px', marginBottom: '14px' }}>
        <div>
          <label className="label-row" style={{ marginBottom: '6px' }}>
            <span>Sender Email Address *</span>
          </label>
          <input
            type="email"
            className="soc-input"
            placeholder="e.g. security-update@company.com"
            value={sender}
            onChange={(e) => setSender(e.target.value)}
            disabled={loading}
          />
        </div>

        <div>
          <label className="label-row" style={{ marginBottom: '6px' }}>
            <span>Display Name (Optional)</span>
          </label>
          <input
            type="text"
            className="soc-input"
            placeholder="e.g. PayPal Security Team"
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            disabled={loading}
          />
        </div>

        <div>
          <label className="label-row" style={{ marginBottom: '6px' }}>
            <span>Reply-To Address (Optional)</span>
          </label>
          <input
            type="email"
            className="soc-input"
            placeholder="e.g. attacker-mailbox@proton.me"
            value={replyTo}
            onChange={(e) => setReplyTo(e.target.value)}
            disabled={loading}
          />
        </div>
      </div>

      {/* Subject Line */}
      <div style={{ marginBottom: '14px' }}>
        <label className="label-row" style={{ marginBottom: '6px' }}>
          <span>Email Subject Line *</span>
        </label>
        <input
          type="text"
          className="soc-input"
          placeholder="e.g. URGENT: Action required on your corporate Microsoft 365 account"
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
          disabled={loading}
        />
      </div>

      {/* Email Body */}
      <div>
        <div className="label-row">
          <span>Email Body Content *</span>
          <span className="label-counter">{body.length} CHARS</span>
        </div>
        <textarea
          className="stream-textarea"
          placeholder="Paste full email text body here..."
          value={body}
          onChange={(e) => setBody(e.target.value)}
          disabled={loading}
          style={{ height: '160px' }}
        />
      </div>

      {/* Optional Raw Headers Toggle */}
      <div style={{ marginTop: '14px' }}>
        <button
          type="button"
          onClick={() => setShowHeaders(!showHeaders)}
          style={{
            background: 'transparent',
            border: 'none',
            color: 'var(--soc-cyan)',
            cursor: 'pointer',
            fontSize: '12.5px',
            fontFamily: 'var(--font-heading)',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            padding: '4px 0'
          }}
        >
          <FileText size={14} />
          <span>{showHeaders ? 'Hide RFC 822 Raw Headers' : 'Include RFC 822 Raw Headers (SPF / DKIM / DMARC)'}</span>
          {showHeaders ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </button>

        {showHeaders && (
          <div style={{ marginTop: '8px' }}>
            <textarea
              className="stream-textarea"
              placeholder="Paste raw email headers (Received, Authentication-Results, SPF, DKIM-Signature)..."
              value={rawHeaders}
              onChange={(e) => setRawHeaders(e.target.value)}
              disabled={loading}
              style={{ height: '120px', fontSize: '12px' }}
            />
          </div>
        )}
      </div>

      {/* Action Buttons */}
      <div className="btn-group">
        <button
          className="cyber-btn btn-primary-blue"
          onClick={handleScan}
          disabled={loading || !subject.trim() || !sender.trim() || !body.trim()}
        >
          <Mail size={16} />
          <span>{loading ? 'ANALYZING EMAIL...' : 'ANALYZE EMAIL'}</span>
        </button>

        <button
          className="cyber-btn btn-accent-red"
          onClick={handleClear}
          disabled={loading || (!subject && !sender && !body)}
        >
          <RotateCcw size={16} />
          <span>RESET FORM</span>
        </button>
      </div>

      {/* Console Output */}
      <CyberConsole logs={logs} />

      {/* Scan Results */}
      {result && <ScanResults result={result} />}
    </div>
  );
};
