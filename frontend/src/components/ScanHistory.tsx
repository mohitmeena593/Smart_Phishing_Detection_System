import React, { useState, useEffect } from 'react';
import {
  Trash2,
  Search,
  Globe,
  MessageSquare,
  Mail,
  X,
  FileSearch,
  Database
} from 'lucide-react';
import { getHistory, getHistoryStats, clearHistory } from '../services/api';
import type { ScanHistoryItem, HistoryStats } from '../types';

interface Props {
  addLog: (text: string, type?: 'normal' | 'info' | 'success' | 'error') => void;
}

export const ScanHistory: React.FC<Props> = ({ addLog }) => {
  const [history, setHistory] = useState<ScanHistoryItem[]>([]);
  const [stats, setStats] = useState<HistoryStats | null>(null);
  const [loading, setLoading] = useState(false);
  const [typeFilter, setTypeFilter] = useState('all');
  const [riskFilter, setRiskFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [selectedScan, setSelectedScan] = useState<ScanHistoryItem | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [histData, statsData] = await Promise.all([
        getHistory({
          scan_type: typeFilter,
          risk_level: riskFilter,
          search: search.trim() || undefined
        }),
        getHistoryStats()
      ]);
      setHistory(histData);
      setStats(statsData);
    } catch (e: any) {
      addLog(`Failed to load scan history: ${e.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [typeFilter, riskFilter]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    loadData();
  };

  const handleClearHistory = async () => {
    if (window.confirm('Are you sure you want to permanently clear all scan records from the database?')) {
      try {
        const res = await clearHistory();
        addLog(`Cleared ${res.cleared_records} scan records from local database.`, 'success');
        setSelectedScan(null);
        await loadData();
      } catch (err: any) {
        addLog(`Error clearing history: ${err.message}`, 'error');
      }
    }
  };

  return (
    <div className="content">
      {/* ─── Real-time Statistics Cards ─── */}
      {stats && (
        <div className="soc-metric-grid" style={{ marginBottom: '18px' }}>
          <div className="soc-metric-card border-blue">
            <div className="metric-header">
              <span className="metric-label">TOTAL SCANS</span>
              <Database size={15} className="text-cyan" />
            </div>
            <div className="metric-value text-cyan">{stats.total_scans}</div>
          </div>

          <div className="soc-metric-card border-critical">
            <div className="metric-header">
              <span className="metric-label">CRITICAL</span>
              <span className="soc-pill soc-pill-info" style={{ color: 'var(--soc-critical)' }}>MALICIOUS</span>
            </div>
            <div className="metric-value text-critical">{stats.risk_distribution.Critical}</div>
          </div>

          <div className="soc-metric-card border-high">
            <div className="metric-header">
              <span className="metric-label">HIGH RISK</span>
              <span className="soc-pill soc-pill-info" style={{ color: 'var(--soc-high)' }}>SUSPICIOUS</span>
            </div>
            <div className="metric-value text-high">{stats.risk_distribution.High}</div>
          </div>

          <div className="soc-metric-card border-low">
            <div className="metric-header">
              <span className="metric-label">LOW RISK</span>
              <span className="soc-pill soc-pill-success">CLEAN</span>
            </div>
            <div className="metric-value text-low">{stats.risk_distribution.Low}</div>
          </div>
        </div>
      )}

      {/* ─── Filter and Search Toolbar ─── */}
      <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
        <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '6px', flex: 1, minWidth: '220px' }}>
          <input
            type="text"
            className="soc-input"
            placeholder="Search target preview by keyword..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button type="submit" className="cyber-btn btn-primary-blue" style={{ flex: 'none', padding: '8px 14px' }}>
            <Search size={14} />
          </button>
        </form>

        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="soc-select"
          >
            <option value="all">ALL VECTOR TYPES</option>
            <option value="url">URL SCANS</option>
            <option value="message">MESSAGE SCANS</option>
            <option value="email">EMAIL SCANS</option>
          </select>

          <select
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
            className="soc-select"
          >
            <option value="all">ALL RISK LEVELS</option>
            <option value="Critical">CRITICAL</option>
            <option value="High">HIGH</option>
            <option value="Medium">MEDIUM</option>
            <option value="Low">LOW</option>
            <option value="Inconclusive">INCONCLUSIVE</option>
          </select>

          <button
            onClick={handleClearHistory}
            className="soc-btn-outline"
            style={{ color: 'var(--soc-critical)', borderColor: 'rgba(239, 68, 68, 0.4)' }}
            title="Permanently Clear History"
          >
            <Trash2 size={13} />
            <span>PURGE</span>
          </button>
        </div>
      </div>

      {/* ─── History Table ─── */}
      {loading ? (
        <div className="soc-empty-state">
          <div className="font-mono text-cyan">FETCHING AUDIT RECORDS...</div>
        </div>
      ) : history.length === 0 ? (
        <div className="soc-empty-state">
          <FileSearch size={36} className="text-muted" />
          <div className="empty-title">No matching audit logs found</div>
          <div className="empty-sub">Adjust your filters or submit a new scan to populate the database.</div>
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
                <th>INDICATORS</th>
                <th>DATE & TIME</th>
                <th>ACTION</th>
              </tr>
            </thead>
            <tbody>
              {history.map((item) => (
                <tr
                  key={item.id}
                  style={{ cursor: 'pointer' }}
                  onClick={() => setSelectedScan(item)}
                >
                  <td>
                    <span className="soc-type-badge">
                      {item.scan_type === 'url' && <Globe size={11} />}
                      {item.scan_type === 'message' && <MessageSquare size={11} />}
                      {item.scan_type === 'email' && <Mail size={11} />}
                      <span>{item.scan_type.toUpperCase()}</span>
                    </span>
                  </td>
                  <td className="font-mono text-truncate" style={{ maxWidth: '240px' }} title={item.target_preview}>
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
                  <td className="font-mono text-xs">
                    {item.indicators_count} flagged
                  </td>
                  <td className="font-mono text-muted text-xs">
                    {new Date(item.created_at).toLocaleString()}
                  </td>
                  <td>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedScan(item);
                      }}
                      className="soc-btn-outline"
                      style={{ padding: '3px 8px', fontSize: '11px' }}
                    >
                      INSPECT
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* ─── Detailed Record Inspector Modal ─── */}
      {selectedScan && (
        <div className="modal-overlay" onClick={() => setSelectedScan(null)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--soc-border)', paddingBottom: '12px', marginBottom: '14px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <FileSearch size={18} className="text-cyan" />
                <span style={{ fontFamily: 'var(--font-heading)', fontSize: '15px', fontWeight: 700 }}>
                  INVESTIGATION RECORD INSPECTOR
                </span>
              </div>
              <button
                onClick={() => setSelectedScan(null)}
                className="header-icon-btn"
                aria-label="Close Inspector"
              >
                <X size={16} />
              </button>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span className="soc-type-badge">{selectedScan.scan_type.toUpperCase()} VECTOR</span>
                <span className={`soc-risk-pill pill-${selectedScan.risk_level}`}>
                  {selectedScan.risk_level.toUpperCase()} ({Math.round(selectedScan.risk_score)}/100)
                </span>
              </div>

              <div>
                <label className="metric-label">TARGET PREVIEW</label>
                <div className="font-mono" style={{ background: 'var(--soc-bg-inset)', border: '1px solid var(--soc-border)', padding: '10px', borderRadius: '6px', fontSize: '12.5px', color: 'var(--soc-cyan)', wordBreak: 'break-all' }}>
                  {selectedScan.target_preview}
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label className="metric-label">VERDICT</label>
                  <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--soc-text-primary)' }}>
                    {selectedScan.verdict}
                  </div>
                </div>

                <div>
                  <label className="metric-label">SCAN TIMESTAMP</label>
                  <div className="font-mono text-muted text-xs">
                    {new Date(selectedScan.created_at).toLocaleString()}
                  </div>
                </div>
              </div>

              {selectedScan.summary && (
                <div>
                  <label className="metric-label">EXPLANATION SUMMARY</label>
                  <div style={{ background: 'var(--soc-bg-inset)', border: '1px solid var(--soc-border)', padding: '10px', borderRadius: '6px', fontSize: '12.5px', color: 'var(--soc-text-secondary)', lineHeight: 1.6 }}>
                    {selectedScan.summary}
                  </div>
                </div>
              )}

              {selectedScan.details?.indicators && selectedScan.details.indicators.length > 0 && (
                <div>
                  <label className="metric-label">IDENTIFIED INDICATORS ({selectedScan.details.indicators.length})</label>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', maxHeight: '140px', overflowY: 'auto' }}>
                    {selectedScan.details.indicators.map((ind: any, idx: number) => (
                      <div key={idx} style={{ background: 'var(--soc-bg-inset)', border: '1px solid var(--soc-border)', padding: '8px 10px', borderRadius: '4px', fontSize: '12px' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                          <span style={{ fontWeight: 600, color: 'var(--soc-text-primary)' }}>{ind.name}</span>
                          <span className={`sev-chip sev-chip-${ind.severity}`}>[{ind.severity}]</span>
                        </div>
                        <div style={{ color: 'var(--soc-text-muted)', fontSize: '11px', marginTop: '2px' }}>{ind.description}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '18px' }}>
              <button
                onClick={() => setSelectedScan(null)}
                className="cyber-btn btn-primary-blue"
                style={{ flex: 'none', padding: '8px 18px' }}
              >
                CLOSE INSPECTOR
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
