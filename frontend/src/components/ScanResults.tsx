import React, { useEffect, useRef, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  AlertOctagon,
  HelpCircle,
  ShieldCheck,
  ListChecks,
  Cpu,
  Zap,
  Brain,
  Layers,
  Fingerprint
} from 'lucide-react';
import type { ScanResponse } from '../types';

interface Props {
  result: ScanResponse;
}

/** Animated typing effect for AI explanation text */
const TypingText: React.FC<{ text: string; speed?: number }> = ({ text, speed = 12 }) => {
  const [displayed, setDisplayed] = useState('');
  const indexRef = useRef(0);

  useEffect(() => {
    setDisplayed('');
    indexRef.current = 0;
    const interval = setInterval(() => {
      if (indexRef.current < text.length) {
        setDisplayed(text.slice(0, indexRef.current + 1));
        indexRef.current += 1;
      } else {
        clearInterval(interval);
      }
    }, speed);
    return () => clearInterval(interval);
  }, [text, speed]);

  return (
    <span>
      {displayed}
      {displayed.length < text.length && (
        <span className="cursor-blink">▋</span>
      )}
    </span>
  );
};

/** Animated score ring with dark theme support */
const ScoreRing: React.FC<{ score: number; riskLevel: string }> = ({ score, riskLevel }) => {
  const radius = 34;
  const circ = 2 * Math.PI * radius;
  const fill = ((100 - score) / 100) * circ;
  const color =
    riskLevel === 'Critical' ? '#ef4444' :
    riskLevel === 'High'     ? '#f97316' :
    riskLevel === 'Medium'   ? '#f59e0b' :
    riskLevel === 'Low'      ? '#10b981' : '#94a3b8';

  return (
    <svg width="84" height="84" viewBox="0 0 84 84">
      <circle cx="42" cy="42" r={radius} fill="none" stroke="#162343" strokeWidth="6" />
      <circle
        cx="42" cy="42" r={radius}
        fill="none"
        stroke={color}
        strokeWidth="6"
        strokeDasharray={`${circ} ${circ}`}
        strokeDashoffset={fill}
        strokeLinecap="round"
        transform="rotate(-90 42 42)"
        style={{ transition: 'stroke-dashoffset 0.6s ease' }}
      />
      <text x="42" y="38" textAnchor="middle" fontSize="14" fontWeight="800"
        fontFamily="var(--font-heading)" fill={color}>
        {Math.round(score)}
      </text>
      <text x="42" y="52" textAnchor="middle" fontSize="9" fontFamily="var(--font-mono)" fill="#94a3b8">
        /100
      </text>
    </svg>
  );
};

export const ScanResults: React.FC<Props> = ({ result }) => {
  const getBannerIcon = () => {
    switch (result.risk_level) {
      case 'Critical': return <AlertOctagon size={28} className="text-critical" />;
      case 'High':     return <AlertTriangle size={28} className="text-high" />;
      case 'Medium':   return <AlertTriangle size={28} className="text-medium" />;
      case 'Low':      return <CheckCircle2  size={28} className="text-low" />;
      default:         return <HelpCircle    size={28} className="text-muted" />;
    }
  };

  const layersList = result.layers ? [
    { data: result.layers.layer1_lexical,       num: 1, label: 'L1: Lexical Analysis' },
    { data: result.layers.layer2_security,      num: 2, label: 'L2: Security & Network' },
    { data: result.layers.layer3_ml,            num: 3, label: 'L3: Machine Learning' },
    { data: result.layers.layer4_threat_intel,  num: 4, label: 'L4: Threat Intelligence' },
    ...(result.layers.layer5_risk_engine ? [{ data: result.layers.layer5_risk_engine, num: 5, label: 'L5: Multi-Factor Risk' }] : []),
    ...(result.layers.layer6_ai_explanation ? [{ data: result.layers.layer6_ai_explanation, num: 6, label: 'L6: AI Explanation' }] : [])
  ] : [];

  return (
    <div className="results-container">
      {/* ─── Risk & Verdict Banner ─── */}
      <div className={`verdict-banner banner-${result.risk_level}`}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          <div>
            {getBannerIcon()}
          </div>
          <div>
            <div className="verdict-title">{result.verdict.toUpperCase()}</div>
            <div style={{ fontSize: '12.5px', fontWeight: 600, opacity: 0.9, marginTop: '2px', fontFamily: 'var(--font-mono)' }}>
              CLASSIFICATION: {result.risk_level.toUpperCase()} RISK LEVEL
            </div>
          </div>
        </div>
        <ScoreRing score={result.risk_score} riskLevel={result.risk_level} />
      </div>

      {/* ─── Target Preview Card ─── */}
      <div style={{ background: 'var(--soc-bg-inset)', border: '1px solid var(--soc-border)', borderRadius: '6px', padding: '10px 14px', display: 'flex', alignItems: 'center', gap: '10px', fontSize: '12px' }}>
        <span className="text-muted" style={{ fontFamily: 'var(--font-heading)', fontWeight: 600 }}>TARGET:</span>
        <span className="font-mono" style={{ color: 'var(--soc-cyan)', wordBreak: 'break-all' }}>{result.target_preview}</span>
      </div>

      {/* ─── AI / Heuristic Explanation Box ─── */}
      <div className="ai-box">
        <div className="ai-box-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{ background: 'rgba(0, 210, 255, 0.1)', padding: '6px', borderRadius: '6px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              {result.ai_available ? <Brain size={16} className="text-cyan" /> : <Cpu size={16} className="text-medium" />}
            </div>
            <div>
              <div style={{ fontFamily: 'var(--font-heading)', fontSize: '13px', fontWeight: 700, color: 'var(--soc-text-primary)' }}>
                {result.ai_available ? 'LOCAL AI INVESTIGATION REASONING' : 'DETERMINISTIC HEURISTIC ANALYSIS'}
              </div>
              <div style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', color: 'var(--soc-text-muted)' }}>
                {result.ai_available
                  ? `Model: ${result.ai_model || 'Local Ollama'} • Privacy-Preserving On-Device Inference`
                  : '5-Layer Deterministic Threat Engine • Ollama Offline'}
              </div>
            </div>
          </div>

          <div className={`ai-status-chip ${result.ai_available ? 'chip-live' : 'chip-fallback'}`}>
            <Zap size={11} />
            <span>{result.ai_available ? 'AI ACTIVE' : 'HEURISTIC'}</span>
          </div>
        </div>

        {!result.ai_available && (
          <div className="heuristic-banner">
            <ShieldCheck size={14} />
            <span>Deterministic engine active: All lexical, network, ML, and threat signatures operational.</span>
          </div>
        )}

        <div className="ai-box-content">
          <TypingText text={result.ai_explanation || 'No detailed explanation provided for this scan.'} speed={10} />
        </div>
      </div>

      {/* ─── Detection Layers Evidence Audit ─── */}
      {layersList.length > 0 && (
        <div>
          <div className="section-heading">
            <Layers size={15} className="text-cyan" />
            <span>MULTI-LAYER DETECTION EVIDENCE</span>
          </div>
          <div className="layers-grid">
            {layersList.map(({ data, num, label }) => (
              <div key={num} className="layer-card">
                <div className="layer-card-header">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span className="layer-num">L{num}</span>
                    <span className="layer-card-title">{data.name || label}</span>
                  </div>
                  <span className={`layer-status-pill pill-${data.status}`}>{data.status}</span>
                </div>
                <div className="layer-card-body">{data.summary}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ─── Identified Threat Indicators ─── */}
      {result.indicators.length > 0 && (
        <div>
          <div className="section-heading" style={{ color: 'var(--soc-critical)' }}>
            <AlertTriangle size={15} />
            <span>IDENTIFIED THREAT INDICATORS ({result.indicators.length})</span>
          </div>
          <div className="indicators-list">
            {result.indicators.map((ind, i) => (
              <div key={i} className={`indicator-item sev-${ind.severity}`}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontWeight: 600, fontSize: '13px', color: 'var(--soc-text-primary)' }}>{ind.name}</span>
                  <span className={`sev-chip sev-chip-${ind.severity}`}>[{ind.severity.toUpperCase()}]</span>
                </div>
                <div style={{ fontSize: '12px', color: 'var(--soc-text-secondary)', marginTop: '4px' }}>{ind.description}</div>
                {ind.evidence && (
                  <div className="evidence-chip">
                    <strong>Evidence:</strong> {ind.evidence}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ─── Extracted Identifiers (Privacy-Masked) ─── */}
      {result.extracted_identifiers && result.extracted_identifiers.length > 0 && (
        <div>
          <div className="section-heading">
            <Fingerprint size={15} className="text-cyan" />
            <span>EXTRACTED IDENTIFIERS ({result.extracted_identifiers.length})</span>
          </div>
          <div className="identifiers-grid">
            {result.extracted_identifiers.map((item, idx) => (
              <div key={idx} className="identifier-card">
                <span className="identifier-type">{item.type.replace(/_/g, ' ')}</span>
                <span className="identifier-value">{item.masked_value}</span>
                <div className="identifier-meta">
                  <span>{item.validation_status.replace(/_/g, ' ')}</span>
                  <span>{item.confidence.toUpperCase()}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ─── Recommended Actions Checklist ─── */}
      {result.recommended_actions.length > 0 && (
        <div className="actions-card">
          <div className="section-heading">
            <ListChecks size={15} className="text-cyan" />
            <span>RECOMMENDED MITIGATION ACTIONS</span>
          </div>
          <ul style={{ paddingLeft: '18px', fontSize: '12.5px', color: 'var(--soc-text-secondary)', lineHeight: 1.8 }}>
            {result.recommended_actions.map((act, idx) => (
              <li key={idx}>{act}</li>
            ))}
          </ul>
        </div>
      )}

      {/* ─── Unverified Checks Disclaimer ─── */}
      {result.unverified_checks.length > 0 && (
        <div className="disclaimer-box">
          <strong>Notice on unverified network checks:</strong>{' '}
          {result.unverified_checks.join('; ')}. The detection engine never presumes safety due to missing or delayed network responses.
        </div>
      )}
    </div>
  );
};
