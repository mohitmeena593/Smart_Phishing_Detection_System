import React, { useState, useEffect } from 'react';
import { Trash2, Search } from 'lucide-react';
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
    if (window.confirm('Are you sure you want to permanently clear all scan records?')) {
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
      {/* Real Real-time Statistics Cards */}
      {stats && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '10px', marginBottom: '20px' }}>
          <div style={{ background: '#ffffff', border: '1px solid #cbd5e1', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '11px', color: '#64748b' }}>TOTAL SCANS</div>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '20px', fontWeight: 800, color: '#00a2ff' }}>
              {stats.total_scans}
            </div>
          </div>

          <div style={{ background: '#ffffff', border: '1px solid #fee2e2', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '11px', color: '#b91c1c' }}>CRITICAL</div>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '20px', fontWeight: 800, color: '#ef4444' }}>
              {stats.risk_distribution.Critical}
            </div>
          </div>

          <div style={{ background: '#ffffff', border: '1px solid #ffedd5', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '11px', color: '#c2410c' }}>HIGH</div>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '20px', fontWeight: 800, color: '#f97316' }}>
              {stats.risk_distribution.High}
            </div>
          </div>

          <div style={{ background: '#ffffff', border: '1px solid #fef3c7', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '11px', color: '#b45309' }}>MEDIUM</div>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '20px', fontWeight: 800, color: '#f59e0b' }}>
              {stats.risk_distribution.Medium}
            </div>
          </div>

          <div style={{ background: '#ffffff', border: '1px solid #dcfce7', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '11px', color: '#15803d' }}>LOW RISK</div>
            <div style={{ fontFamily: 'var(--font-cyber)', fontSize: '20px', fontWeight: 800, color: '#22c55e' }}>
              {stats.risk_distribution.Low}
            </div>
          </div>
        </div>
      )}

      {/* Filter and Search Bar */}
      <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
        <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '6px', flex: 1, minWidth: '240px' }}>
          <input
            type="text"
            placeholder="Search target preview..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            style={{ flex: 1, padding: '8px 12px', background: '#f0f4f8', border: '1.5px solid #cbd5e1', borderRadius: '6px', fontFamily: 'var(--font-mono)', fontSize: '13px' }}
          />
          <button type="submit" className="cyber-btn btn-primary-blue" style={{ padding: '8px 16px', fontSize: '12px' }}>
            <Search size={14} />
          </button>
        </form>

        <div style={{ display: 'flex', gap: '8px' }}>
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            style={{ padding: '8px 10px', background: '#f0f4f8', border: '1.5px solid #cbd5e1', borderRadius: '6px', fontFamily: 'var(--font-cyber)', fontSize: '12px' }}
          >
            <option value="all">ALL TYPES</option>
            <option value="url">URL SCANS</option>
            <option value="message">MESSAGE SCANS</option>
            <option value="email">EMAIL SCANS</option>
          </select>

          <select
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
            style={{ padding: '8px 10px', background: '#f0f4f8', border: '1.5px solid #cbd5e1', borderRadius: '6px', fontFamily: 'var(--font-cyber)', fontSize: '12px' }}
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
            className="cyber-btn btn-accent-red"
            style={{ padding: '8px 14px', fontSize: '12px' }}
            title="Clear all stored history"
          >
            <Trash2 size={14} />
            CLEAR
          </button>
        </div>
      </div>

      {/* History Table */}
      {loading ? (
        <div style={{ textAlign: 'center', padding: '30px', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
          Querying local SQLite audit records...
        </div>
      ) : history.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '30px', background: '#ffffff', borderRadius: '8px', border: '1px dashed #cbd5e1', color: '#64748b' }}>
          No scan records found matching filters. Scans performed in the URL, Message, or Email scanner will appear here.
        </div>
      ) : (
        <div style={{ overflowX: 'auto', background: '#ffffff', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
          <table className="history-table">
            <thead>
              <tr>
                <th>TIMESTAMP</th>
                <th>TYPE</th>
                <th>TARGET PREVIEW</th>
                <th>RISK LEVEL</th>
                <th>SCORE</th>
                <th>VERDICT</th>
              </tr>
            </thead>
            <tbody>
              {history.map((item) => (
                <tr
                  key={item.id}
                  onClick={() => setSelectedScan(item)}
                  style={{ cursor: 'pointer', background: selectedScan?.id === item.id ? '#eff6ff' : undefined }}
                >
                  <td style={{ fontSize: '11px', color: '#64748b', whiteSpace: 'nowrap' }}>
                    {new Date(item.created_at).toLocaleString()}
                  </td>
                  <td>
                    <span style={{ textTransform: 'uppercase', fontSize: '11px', fontWeight: 700, color: '#0284c7' }}>
                      {item.scan_type}
                    </span>
                  </td>
                  <td style={{ maxWidth: '300px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {item.target_preview}
                  </td>
                  <td>
                    <span
                      style={{
                        fontSize: '11px',
                        fontWeight: 700,
                        padding: '2px 8px',
                        borderRadius: '4px',
                        background: item.risk_level === 'Critical' ? '#fee2e2' : item.risk_level === 'High' ? '#ffedd5' : item.risk_level === 'Medium' ? '#fef3c7' : '#dcfce7',
                        color: item.risk_level === 'Critical' ? '#dc2626' : item.risk_level === 'High' ? '#ea580c' : item.risk_level === 'Medium' ? '#d97706' : '#15803d'
                      }}
                    >
                      {item.risk_level}
                    </span>
                  </td>
                  <td style={{ fontWeight: 700 }}>{item.risk_score.toFixed(1)}</td>
                  <td style={{ fontSize: '12px', color: '#334155' }}>{item.verdict}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Selected Scan Drill-Down Inspector */}
      {selectedScan && (
        <div style={{ marginTop: '20px', background: '#f8fafc', border: '1.5px solid #00a2ff', borderRadius: '10px', padding: '16px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
            <span style={{ fontFamily: 'var(--font-cyber)', fontSize: '14px', fontWeight: 700, color: '#0284c7' }}>
              RECORD INSPECTOR // {selectedScan.scan_id}
            </span>
            <button
              onClick={() => setSelectedScan(null)}
              style={{ background: 'transparent', border: 'none', color: '#64748b', cursor: 'pointer', fontFamily: 'var(--font-mono)' }}
            >
              [CLOSE X]
            </button>
          </div>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '12px', color: '#334155' }}>
            <div><strong>Target:</strong> {selectedScan.target_preview}</div>
            <div><strong>Recorded:</strong> {new Date(selectedScan.created_at).toLocaleString()}</div>
            <div><strong>Summary:</strong> {selectedScan.summary}</div>
            {selectedScan.details?.ai_explanation && (
              <div style={{ marginTop: '8px', background: '#ffffff', padding: '10px', borderRadius: '6px', border: '1px solid #cbd5e1' }}>
                <strong>Explanation:</strong>
                <p style={{ marginTop: '4px', lineHeight: 1.5 }}>{selectedScan.details.ai_explanation}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
