import React, { useState } from 'react';
import { Search, RotateCcw } from 'lucide-react';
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
    addLog('Input buffer cleared by user.', 'info');
  };

  const handleScan = async () => {
    const trimmed = inputUrl.trim();
    if (!trimmed) {
      addLog('ERROR: Input stream buffer is empty! Paste a valid URL.', 'error');
      return;
    }

    setLoading(true);
    setResult(null);
    addLog(`Initiating inspection protocol for target: ${trimmed}`);
    addLog('Executing Layer 1: Lexical and structural character vector extraction...', 'info');

    try {
      if (deepCheck) {
        addLog('Layer 2: Validating host DNS, TLS certificate, and redirect hops (SSRF safe)...', 'info');
      }
      addLog('Layer 3: Querying Scikit-learn calibrated Random Forest classifier...', 'info');
      addLog('Layer 4: Inspecting threat intelligence feeds and signature cache...', 'info');

      const response = await scanUrl(trimmed, deepCheck);
      setResult(response);

      addLog(`Layer 5: Evidence aggregated. Score: ${response.risk_score}/100 [${response.risk_level} Risk]`, 'success');
      if (response.ai_available) {
        addLog(`Layer 6: Local AI (${response.ai_model || 'Ollama'}) generated security explanation.`, 'success');
      } else {
        addLog('Layer 6: Ollama offline; deterministic security synthesis active.', 'info');
      }
      addLog(`SUCCESS: Scan finished with verdict: ${response.verdict.toUpperCase()}`, 'success');
      onScanComplete();
    } catch (err: any) {
      addLog(`ERROR: ${err.message || 'Detection failed'}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="content">
      <div className="label-row">
        <span>Input Stream</span>
        <span>{inputUrl.length} CHARACTERS</span>
      </div>

      <textarea
        className="stream-textarea"
        placeholder="Paste malicious payload or URL here..."
        value={inputUrl}
        onChange={(e) => setInputUrl(e.target.value)}
        disabled={loading}
      />

      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '12px', fontSize: '13px', color: '#475569' }}>
        <input
          type="checkbox"
          id="deepCheck"
          checked={deepCheck}
          onChange={(e) => setDeepCheck(e.target.checked)}
          style={{ accentColor: '#00a2ff', cursor: 'pointer' }}
        />
        <label htmlFor="deepCheck" style={{ cursor: 'pointer', fontFamily: 'var(--font-mono)' }}>
          Enable Deep Network Checks (DNS Resolution, SSL Handshake, SSRF Safe Redirect Tracer)
        </label>
      </div>

      <div className="btn-group">
        <button
          className="cyber-btn btn-primary-blue"
          onClick={handleScan}
          disabled={loading || !inputUrl.trim()}
        >
          <Search size={18} />
          {loading ? 'ANALYZING STREAM...' : 'ANALYZE URL'}
        </button>

        <button
          className="cyber-btn btn-accent-red"
          onClick={handleClear}
          disabled={loading || !inputUrl}
        >
          <RotateCcw size={18} />
          CLEAR STREAM
        </button>
      </div>

      {/* Cyber Console Log */}
      <CyberConsole logs={logs} />

      {/* Inspection Results */}
      {result && <ScanResults result={result} />}
    </div>
  );
};
