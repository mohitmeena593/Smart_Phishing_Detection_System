import type {
  ScanResponse,
  ScanHistoryItem,
  HistoryStats,
  HealthStatus,
  SystemSettings
} from '../types';
import { API_V1 } from '../config';

const API_BASE = API_V1;

export async function scanUrl(url: string, deepCheck: boolean = true): Promise<ScanResponse> {
  const resp = await fetch(`${API_BASE}/scan/url`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, deep_check: deepCheck })
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: 'Network request failed' }));
    throw new Error(err.detail || 'URL Scan failed');
  }
  return resp.json();
}

export async function scanMessage(content: string, senderInfo?: string): Promise<ScanResponse> {
  const resp = await fetch(`${API_BASE}/scan/message`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content, sender_info: senderInfo || null })
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: 'Network request failed' }));
    throw new Error(err.detail || 'Message Scan failed');
  }
  return resp.json();
}

export async function scanEmail(data: {
  subject: string;
  sender: string;
  display_name?: string;
  reply_to?: string;
  body: string;
  raw_headers?: string;
}): Promise<ScanResponse> {
  const resp = await fetch(`${API_BASE}/scan/email`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: 'Network request failed' }));
    throw new Error(err.detail || 'Email Scan failed');
  }
  return resp.json();
}

export async function getHistory(params?: {
  limit?: number;
  offset?: number;
  scan_type?: string;
  risk_level?: string;
  search?: string;
}): Promise<ScanHistoryItem[]> {
  const url = new URL(`${API_BASE}/history`);
  if (params?.limit) url.searchParams.set('limit', String(params.limit));
  if (params?.offset) url.searchParams.set('offset', String(params.offset));
  if (params?.scan_type && params.scan_type !== 'all') url.searchParams.set('scan_type', params.scan_type);
  if (params?.risk_level && params.risk_level !== 'all') url.searchParams.set('risk_level', params.risk_level);
  if (params?.search) url.searchParams.set('search', params.search);

  const resp = await fetch(url.toString());
  if (!resp.ok) throw new Error('Failed to fetch history');
  return resp.json();
}

export async function getHistoryStats(): Promise<HistoryStats> {
  const resp = await fetch(`${API_BASE}/history/stats`);
  if (!resp.ok) throw new Error('Failed to fetch statistics');
  return resp.json();
}

export async function clearHistory(): Promise<{ cleared_records: number }> {
  const resp = await fetch(`${API_BASE}/history`, { method: 'DELETE' });
  if (!resp.ok) throw new Error('Failed to clear history');
  return resp.json();
}

export async function getHealth(): Promise<HealthStatus> {
  const resp = await fetch(`${API_BASE}/health`);
  if (!resp.ok) throw new Error('Failed to check service health');
  return resp.json();
}

export async function getSettings(): Promise<SystemSettings> {
  const resp = await fetch(`${API_BASE}/settings`);
  if (!resp.ok) throw new Error('Failed to fetch settings');
  return resp.json();
}

export async function updateSettings(data: {
  ollama_model?: string;
  ollama_base_url?: string;
  mask_history?: boolean;
}): Promise<any> {
  const resp = await fetch(`${API_BASE}/settings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  if (!resp.ok) throw new Error('Failed to update settings');
  return resp.json();
}
