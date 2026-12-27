import React, { useState } from 'react';
import { Search, RotateCcw, Globe } from 'lucide-react';
import { CyberConsole } from './CyberConsole';
import type { LogEntry } from './CyberConsole';
import { ScanResults } from './ScanResults';
import { scanUrl } from '../services/api';
import type { ScanResponse } from '../types';

interface Props {
  addLog: (text: string, type?: 'normal' | 'info' | 'success' | 'error') => void;
  logs: LogEntry[];
  onScanComplete: () => void;
}

export const UrlScanner: React.FC<Props> = ({ addLog, logs, onScanComplete }) => {
  const [inputUrl, setInputUrl] = useState('');
  const [deepCheck, setDeepCheck] = useState(true);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScanResponse | null>(null);

  const handleClear = () => {
    setInputUrl('');
    setResult(null);
    addLog('Input buffer cleared by analyst.', 'info');
  };

  const handleScan = async () => {
    const trimmed = inputUrl.trim();
    if (!trimmed) {
      addLog('ERROR: Target input is empty. Paste a valid URL to analyze.', 'error');
      return;
    }

    setLoading(true);
    setResult(null);
    addLog(`Initiating multi-layer analysis for target: ${trimmed}`);
    addLog('Layer 1: Lexical, Shannon entropy, and structural character extraction...', 'info');

    try {
      if (deepCheck) {
        addLog('Layer 2: Probing host DNS, TLS certificate, and redirect hops (SSRF-guarded)...', 'info');
      }
      addLog('Layer 3: Scoring with trained Random Forest classifier...', 'info');
      addLog('Layer 4: Checking threat intelligence feeds and known phishing signatures...', 'info');

      const response = await scanUrl(trimmed, deepCheck);
      setResult(response);

      addLog(`Layer 5: Risk calculated: ${response.risk_score}/100 [${response.risk_level} Risk]`, 'success');
      if (response.ai_available) {
        addLog(`Layer 6: Local AI (${response.ai_model || 'Ollama'}) generated analyst explanation.`, 'success');
      } else {
        addLog('Layer 6: Ollama offline; deterministic heuristic explanation generated.', 'info');
      }
      addLog(`VERDICT: ${response.verdict.toUpperCase()}`, 'success');
      onScanComplete();
    } catch (err: any) {
      addLog(`ERROR: ${err.message || 'Inspection failed'}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="content">
      <div className="label-row">
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Globe size={16} className="text-cyan" />
          <span>Target URL Stream</span>
        </div>
        <span className="label-counter">{inputUrl.length} CHARS</span>
      </div>

      <textarea
        className="stream-textarea"
        placeholder="Paste suspicious URL here (e.g. http://secure-login.apple-support.attacker-id.com/verify)..."
        value={inputUrl}
        onChange={(e) => setInputUrl(e.target.value)}
        disabled={loading}
      />

      <div className="preset-row">
        <span className="preset-label">TRY SAMPLE:</span>
        <button
          type="button"
          className="preset-chip"
          disabled={loading}
          onClick={() => setInputUrl('http://account-security.login.verify-now.example.com/confirm')}
        >
          Suspicious Login URL
        </button>
        <button
          type="button"
          className="preset-chip"
          disabled={loading}
          onClick={() => setInputUrl('http://paypal.account-verify.suspicious-login.top/signin.php')}
        >
          Brand Impersonation
        </button>
        <button
          type="button"
          className="preset-chip"
          disabled={loading}
          onClick={() => setInputUrl('https://www.wikipedia.org')}
        >
          Benign HTTPS Site
        </button>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '12px', fontSize: '12.5px', color: 'var(--soc-text-secondary)' }}>
        <input
          type="checkbox"
          id="deepCheck"
          checked={deepCheck}
          onChange={(e) => setDeepCheck(e.target.checked)}
          style={{ accentColor: 'var(--soc-cyan)', cursor: 'pointer' }}
        />
        <label htmlFor="deepCheck" style={{ cursor: 'pointer', fontFamily: 'var(--font-sans)' }}>
          Enable Deep Network Checks (DNS Resolution, SSL Handshake, SSRF Safe Redirect Tracer)
        </label>
      </div>

      <div className="btn-group">
        <button
          className="cyber-btn btn-primary-blue"
          onClick={handleScan}
          disabled={loading || !inputUrl.trim()}
        >
          <Search size={16} />
          <span>{loading ? 'ANALYZING STREAM...' : 'ANALYZE URL'}</span>
        </button>

        <button
          className="cyber-btn btn-accent-red"
          onClick={handleClear}
          disabled={loading || !inputUrl}
        >
          <RotateCcw size={16} />
          <span>CLEAR INPUT</span>
        </button>
      </div>

      {/* Console Output */}
      <CyberConsole logs={logs} />

      {/* Inspection Results */}
      {result && <ScanResults result={result} />}
    </div>
  );
};
