import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  AlertTriangle,
  Globe,
  MessageSquare,
  Mail,
  ArrowRight,
  Activity,
  Layers,
  Database,
  RefreshCw
} from 'lucide-react';
import { getHistoryStats, getHistory } from '../services/api';
import type { HistoryStats, ScanHistoryItem } from '../types';

interface Props {
  onNavigate: (tab: 'url' | 'message' | 'email' | 'history') => void;
  isOnline: boolean;
  aiStatus: {
    running: boolean;
    activeModel: string;
  };
}

export const Dashboard: React.FC<Props> = ({ onNavigate, isOnline, aiStatus }) => {
  const [stats, setStats] = useState<HistoryStats | null>(null);
  const [recentScans, setRecentScans] = useState<ScanHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const [statsData, histData] = await Promise.all([
        getHistoryStats(),
        getHistory({ limit: 5 })
      ]);
      setStats(statsData);
      setRecentScans(histData);
    } catch {
      // Backend may be offline or starting up
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  const total = stats?.total_scans || 0;
  const criticalCount = stats?.risk_distribution?.Critical || 0;
  const highCount = stats?.risk_distribution?.High || 0;
  const mediumCount = stats?.risk_distribution?.Medium || 0;
  const lowCount = stats?.risk_distribution?.Low || 0;
  const inconclusiveCount = stats?.risk_distribution?.Inconclusive || 0;

  const urlCount = stats?.type_distribution?.url || 0;
  const msgCount = stats?.type_distribution?.message || 0;
  const emailCount = stats?.type_distribution?.email || 0;

  const getPercent = (count: number) => {
    if (!total || total === 0) return 0;
    return Math.round((count / total) * 100);
  };

  return (
    <div className="content">
      {/* ─── Top Telemetry Banner ─── */}
      <div className="soc-banner">
        <div className="soc-banner-info">
          <div className="soc-banner-badge">
            <Activity size={14} className="text-cyan" />
            <span>OPERATIONAL TELEMETRY</span>
          </div>
          <h2 className="soc-banner-title">Security Operations Center Overview</h2>
          <p className="soc-banner-sub">
            Real-time multi-layer phishing detection telemetry, threat distribution, and investigation activity.
          </p>
        </div>

        <div className="soc-banner-actions">
          <button
            onClick={loadDashboardData}
            disabled={loading}
            className="soc-btn-outline"
            title="Refresh Dashboard Data"
            aria-label="Refresh Dashboard Data"
          >
            <RefreshCw size={14} className={loading ? 'spin-icon' : ''} />
            <span>REFRESH</span>
          </button>
        </div>
      </div>

      {/* ─── Metric Cards Grid ─── */}
      <div className="soc-metric-grid">
        <div className="soc-metric-card border-blue">
          <div className="metric-header">
            <span className="metric-label">TOTAL SCANS ANALYZED</span>
            <div className="metric-icon-badge cyan">
              <Database size={16} className="text-cyan" />
            </div>
          </div>
          <div className="metric-value text-cyan">{total}</div>
          <div className="metric-footer">
            <span>All monitored vectors</span>
          </div>
        </div>

        <div className="soc-metric-card border-critical">
          <div className="metric-header">
            <span className="metric-label">CRITICAL THREATS</span>
            <div className="metric-icon-badge critical">
              <ShieldAlert size={16} className="text-critical" />
            </div>
          </div>
          <div className="metric-value text-critical">{criticalCount}</div>
          <div className="metric-footer">
            <span>{getPercent(criticalCount)}% of total scans</span>
          </div>
        </div>

        <div className="soc-metric-card border-high">
          <div className="metric-header">
            <span className="metric-label">HIGH RISK SUSPICIOUS</span>
            <div className="metric-icon-badge high">
              <AlertTriangle size={16} className="text-high" />
            </div>
          </div>
          <div className="metric-value text-high">{highCount}</div>
          <div className="metric-footer">
            <span>{getPercent(highCount)}% of total scans</span>
          </div>
        </div>

        <div className="soc-metric-card border-low">
          <div className="metric-header">
            <span className="metric-label">CLEAN / LOW RISK</span>
            <div className="metric-icon-badge low">
              <ShieldCheck size={16} className="text-low" />
            </div>
          </div>
          <div className="metric-value text-low">{lowCount}</div>
          <div className="metric-footer">
            <span>{getPercent(lowCount)}% of total scans</span>
          </div>
        </div>
      </div>

      {/* ─── Visual Distribution & Quick Actions ─── */}
      <div className="soc-grid-2col">
        {/* Risk Distribution Breakdown */}
        <div className="soc-panel">
          <div className="soc-panel-header">
            <div className="soc-panel-title">
              <Layers size={16} className="text-cyan" />
              <span>THREAT RISK SPECTRUM</span>
            </div>
            <span className="soc-pill soc-pill-info">{total} RECORDS</span>
          </div>

          <div className="spectrum-bars">
            <div className="spectrum-item">
              <div className="spectrum-label-row">
                <span className="spectrum-name text-critical">Critical Risk</span>
                <span className="spectrum-meta">{criticalCount} ({getPercent(criticalCount)}%)</span>
              </div>
              <div className="spectrum-track">
                <div
                  className="spectrum-fill bg-critical"
                  style={{ width: `${getPercent(criticalCount)}%` }}
                />
              </div>
            </div>

            <div className="spectrum-item">
              <div className="spectrum-label-row">
                <span className="spectrum-name text-high">High Risk</span>
                <span className="spectrum-meta">{highCount} ({getPercent(highCount)}%)</span>
              </div>
              <div className="spectrum-track">
                <div
                  className="spectrum-fill bg-high"
                  style={{ width: `${getPercent(highCount)}%` }}
                />
              </div>
            </div>

            <div className="spectrum-item">
              <div className="spectrum-label-row">
                <span className="spectrum-name text-medium">Medium Risk</span>
                <span className="spectrum-meta">{mediumCount} ({getPercent(mediumCount)}%)</span>
              </div>
              <div className="spectrum-track">
                <div
                  className="spectrum-fill bg-medium"
                  style={{ width: `${getPercent(mediumCount)}%` }}
                />
              </div>
            </div>

            <div className="spectrum-item">
              <div className="spectrum-label-row">
                <span className="spectrum-name text-low">Low Risk / Safe</span>
                <span className="spectrum-meta">{lowCount} ({getPercent(lowCount)}%)</span>
              </div>
              <div className="spectrum-track">
                <div
                  className="spectrum-fill bg-low"
                  style={{ width: `${getPercent(lowCount)}%` }}
                />
              </div>
            </div>

            {inconclusiveCount > 0 && (
              <div className="spectrum-item">
                <div className="spectrum-label-row">
                  <span className="spectrum-name text-muted">Inconclusive</span>
                  <span className="spectrum-meta">{inconclusiveCount} ({getPercent(inconclusiveCount)}%)</span>
                </div>
                <div className="spectrum-track">
                  <div
                    className="spectrum-fill bg-muted"
                    style={{ width: `${getPercent(inconclusiveCount)}%` }}
                  />
                </div>
              </div>
            )}
          </div>

          {/* Scanned Vectors Summary */}
          <div className="vector-pills-row">
            <div className="vector-pill">
              <Globe size={13} className="text-cyan" />
              <span>URLs: <strong>{urlCount}</strong></span>
            </div>
            <div className="vector-pill">
              <MessageSquare size={13} className="text-cyan" />
              <span>Messages: <strong>{msgCount}</strong></span>
            </div>
            <div className="vector-pill">
              <Mail size={13} className="text-cyan" />
              <span>Emails: <strong>{emailCount}</strong></span>
            </div>
          </div>
        </div>

        {/* Quick Launch Investigation Vectors */}
        <div className="soc-panel">
          <div className="soc-panel-header">
            <div className="soc-panel-title">
              <ShieldCheck size={16} className="text-cyan" />
              <span>ACTIVE SCAN PROTOCOLS</span>
            </div>
            <span className="soc-pill soc-pill-success">READY</span>
          </div>

          <div className="vector-launch-list">
            <div className="launch-card" onClick={() => onNavigate('url')}>
              <div className="launch-icon bg-cyan-soft">
                <Globe size={20} className="text-cyan" />
              </div>
              <div className="launch-info">
                <div className="launch-title">URL Deep Vector Scanner</div>
                <div className="launch-desc">
                  Lexical analysis, DNS/TLS verification, Random Forest ML, and threat feeds.
                </div>
              </div>
              <ArrowRight size={18} className="launch-arrow" />
            </div>

            <div className="launch-card" onClick={() => onNavigate('message')}>
              <div className="launch-icon bg-blue-soft">
                <MessageSquare size={20} className="text-blue" />
              </div>
              <div className="launch-info">
                <div className="launch-title">SMS / WhatsApp Message Scanner</div>
                <div className="launch-desc">
                  Natural language urgency heuristics, financial coercion, and safe link extraction.
                </div>
              </div>
              <ArrowRight size={18} className="launch-arrow" />
            </div>

            <div className="launch-card" onClick={() => onNavigate('email')}>
              <div className="launch-icon bg-indigo-soft">
                <Mail size={20} className="text-indigo" />
              </div>
              <div className="launch-info">
                <div className="launch-title">Email Phishing & Spoofing Analyzer</div>
                <div className="launch-desc">
                  Brand impersonation, Reply-To routing traps, and dangerous attachments.
                </div>
              </div>
              <ArrowRight size={18} className="launch-arrow" />
            </div>
          </div>
        </div>
      </div>

      {/* ─── Recent Investigation Activity ─── */}
      <div className="soc-panel" style={{ marginTop: '20px' }}>
        <div className="soc-panel-header">
          <div className="soc-panel-title">
            <Activity size={16} className="text-cyan" />
            <span>RECENT INVESTIGATIONS</span>
          </div>
          <button
            onClick={() => onNavigate('history')}
            className="soc-btn-link"
          >
            <span>View Full Audit Log</span>
            <ArrowRight size={14} />
          </button>
        </div>

        {recentScans.length === 0 ? (
          <div className="soc-empty-state">
            <ShieldCheck size={36} className="text-muted" />
            <div className="empty-title">No Scan Investigations Recorded Yet</div>
            <div className="empty-sub">
              Launch a scan above to analyze suspicious URLs, text messages, or emails.
            </div>
          </div>
        ) : (
          <div className="table-responsive">
            <table className="soc-table">
              <thead>
                <tr>
                  <th>TYPE</th>
                  <th>TARGET PREVIEW</th>
                  <th>RISK LEVEL</th>
                  <th>SCORE</th>
                  <th>VERDICT</th>
                  <th>DATE & TIME</th>
                </tr>
              </thead>
              <tbody>
                {recentScans.map((item) => (
                  <tr key={item.id}>
                    <td>
                      <span className="soc-type-badge">
                        {item.scan_type === 'url' && <Globe size={12} />}
                        {item.scan_type === 'message' && <MessageSquare size={12} />}
                        {item.scan_type === 'email' && <Mail size={12} />}
                        <span>{item.scan_type.toUpperCase()}</span>
                      </span>
                    </td>
                    <td className="font-mono text-truncate" style={{ maxWidth: '280px' }}>
                      {item.target_preview}
                    </td>
                    <td>
                      <span className={`soc-risk-pill pill-${item.risk_level}`}>
                        {item.risk_level.toUpperCase()}
                      </span>
                    </td>
                    <td className="font-mono font-bold">
                      {Math.round(item.risk_score)}/100
                    </td>
                    <td>
                      <span className="verdict-cell-text">{item.verdict}</span>
                    </td>
                    <td className="font-mono text-muted text-xs">
                      {new Date(item.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* ─── Engine Architecture Status ─── */}
      <div className="soc-engine-footer">
        <div className="engine-status-row">
          <div className="engine-item">
            <div className={`status-dot ${isOnline ? 'online' : 'offline'}`} />
            <span>Database: {isOnline ? 'Connected' : 'Offline'}</span>
          </div>
          <div className="engine-item">
            <div className={`status-dot ${aiStatus.running ? 'online' : 'heuristic'}`} />
            <span>AI Reasoning: {aiStatus.running ? `Local Ollama (${aiStatus.activeModel})` : 'Deterministic Heuristic Fallback'}</span>
          </div>
          <div className="engine-item">
            <div className="status-dot online" />
            <span>Detection Layers: 6 Multi-Vector Layers Active</span>
          </div>
        </div>
      </div>
    </div>
  );
};
