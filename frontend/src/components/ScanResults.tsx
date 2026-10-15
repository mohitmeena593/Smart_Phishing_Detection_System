import React from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  AlertOctagon,
  HelpCircle,
  ShieldCheck,
  Bot,
  ListChecks
} from 'lucide-react';
import type { ScanResponse } from '../types';

interface Props {
  result: ScanResponse;
}

export const ScanResults: React.FC<Props> = ({ result }) => {
  const getBannerIcon = () => {
    switch (result.risk_level) {
      case 'Critical':
        return <AlertOctagon size={28} color="#dc2626" />;
      case 'High':
        return <AlertTriangle size={28} color="#ea580c" />;
      case 'Medium':
        return <AlertTriangle size={28} color="#d97706" />;
      case 'Low':
        return <CheckCircle2 size={28} color="#16a34a" />;
      default:
        return <HelpCircle size={28} color="#64748b" />;
    }
  };

  return (
    <div className="results-container">
      {/* Risk & Verdict Banner */}
      <div className={`verdict-banner banner-${result.risk_level}`}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          {getBannerIcon()}
          <div>
            <div className="verdict-title">
              {result.verdict.toUpperCase()}
            </div>
            <div style={{ fontSize: '13px', fontWeight: 600, opacity: 0.9 }}>
              Classification: {result.risk_level} Risk Level
            </div>
          </div>
        </div>

        <div className="score-badge">
          SCORE: {result.risk_score.toFixed(1)} / 100
        </div>
      </div>

      {/* Local AI / Grounded Explanation Box */}
      <div className="ai-box">
        <div className="ai-box-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Bot size={18} color="#00a2ff" />
            <span>AI SECURITY TRIAGE EXPLANATION</span>
          </div>
          <span
            style={{
              fontSize: '11px',
              fontFamily: 'var(--font-mono)',
              padding: '2px 8px',
              borderRadius: '4px',
              background: result.ai_available ? '#dcfce7' : '#f1f5f9',
              color: result.ai_available ? '#15803d' : '#64748b'
            }}
          >
            {result.ai_available ? `MODEL: ${result.ai_model || 'LLM'}` : 'DETERMINISTIC FALLBACK'}
          </span>
        </div>
        <div className="ai-box-content">{result.ai_explanation}</div>
      </div>

      {/* Detection Layers Breakdown */}
      {result.layers && (
        <div>
          <div
            style={{
              fontFamily: 'var(--font-cyber)',
              fontSize: '14px',
              fontWeight: 700,
              color: 'var(--primary-cyan)',
              marginBottom: '10px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            <ShieldCheck size={16} />
            <span>DETECTION LAYERS EVIDENCE AUDIT</span>
          </div>

          <div className="layers-grid">
            {/* Layer 1 */}
            <div className="layer-card">
              <div className="layer-card-header">
                <span className="layer-card-title">{result.layers.layer1_lexical.name}</span>
                <span className={`layer-status-pill pill-${result.layers.layer1_lexical.status}`}>
                  {result.layers.layer1_lexical.status}
                </span>
              </div>
              <div className="layer-card-body">{result.layers.layer1_lexical.summary}</div>
            </div>

            {/* Layer 2 */}
            <div className="layer-card">
              <div className="layer-card-header">
                <span className="layer-card-title">{result.layers.layer2_security.name}</span>
                <span className={`layer-status-pill pill-${result.layers.layer2_security.status}`}>
                  {result.layers.layer2_security.status}
                </span>
              </div>
              <div className="layer-card-body">{result.layers.layer2_security.summary}</div>
            </div>

            {/* Layer 3 */}
            <div className="layer-card">
              <div className="layer-card-header">
                <span className="layer-card-title">{result.layers.layer3_ml.name}</span>
                <span className={`layer-status-pill pill-${result.layers.layer3_ml.status}`}>
                  {result.layers.layer3_ml.status}
                </span>
              </div>
              <div className="layer-card-body">{result.layers.layer3_ml.summary}</div>
            </div>

            {/* Layer 4 */}
            <div className="layer-card">
              <div className="layer-card-header">
                <span className="layer-card-title">{result.layers.layer4_threat_intel.name}</span>
                <span className={`layer-status-pill pill-${result.layers.layer4_threat_intel.status}`}>
                  {result.layers.layer4_threat_intel.status}
                </span>
              </div>
              <div className="layer-card-body">{result.layers.layer4_threat_intel.summary}</div>
            </div>
          </div>
        </div>
      )}

      {/* Concrete Security Indicators */}
      {result.indicators.length > 0 && (
        <div>
          <div
            style={{
              fontFamily: 'var(--font-cyber)',
              fontSize: '14px',
              fontWeight: 700,
              color: '#dc2626',
              marginBottom: '10px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            <AlertTriangle size={16} />
            <span>IDENTIFIED THREAT INDICATORS ({result.indicators.length})</span>
          </div>

          <div className="indicators-list">
            {result.indicators.map((ind, i) => (
              <div key={i} className={`indicator-item sev-${ind.severity}`}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontWeight: 700, fontSize: '13px', color: '#0f172a' }}>
                    {ind.name}
                  </span>
                  <span
                    style={{
                      fontSize: '11px',
                      fontFamily: 'var(--font-mono)',
                      fontWeight: 700,
                      textTransform: 'uppercase',
                      color: ind.severity === 'critical' ? '#dc2626' : ind.severity === 'high' ? '#ea580c' : '#d97706'
                    }}
                  >
                    [{ind.severity}]
                  </span>
                </div>
                <div style={{ fontSize: '12px', color: '#475569', marginTop: '4px' }}>
                  {ind.description}
                </div>
                {ind.evidence && (
                  <div
                    style={{
                      fontFamily: 'var(--font-mono)',
                      fontSize: '11px',
                      background: '#f8fafc',
                      padding: '4px 8px',
                      borderRadius: '4px',
                      marginTop: '6px',
                      color: '#0284c7'
                    }}
                  >
                    Evidence: {ind.evidence}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommended Action Checklist */}
      {result.recommended_actions.length > 0 && (
        <div
          style={{
            background: '#ffffff',
            border: '1px solid #e2e8f0',
            borderRadius: '10px',
            padding: '18px'
          }}
        >
          <div
            style={{
              fontFamily: 'var(--font-cyber)',
              fontSize: '13px',
              fontWeight: 700,
              color: '#0f172a',
              marginBottom: '10px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            <ListChecks size={16} color="#00a2ff" />
            <span>RECOMMENDED MITIGATION ACTIONS</span>
          </div>
          <ul style={{ paddingLeft: '20px', fontSize: '13px', color: '#334155', lineHeight: 1.6 }}>
            {result.recommended_actions.map((act, idx) => (
              <li key={idx}>{act}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Unverified Checks Disclaimer */}
      {result.unverified_checks.length > 0 && (
        <div
          style={{
            fontSize: '12px',
            color: '#64748b',
            background: '#f8fafc',
            border: '1px dashed #cbd5e1',
            borderRadius: '8px',
            padding: '10px 14px'
          }}
        >
          <strong>Notice on uncompleted checks:</strong>{' '}
          {result.unverified_checks.join('; ')}. The detection engine never assumes safety due to missing records.
        </div>
      )}
    </div>
  );
};
