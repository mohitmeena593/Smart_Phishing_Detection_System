export interface ExtractedIdentifier {
  type: 'indian_mobile' | 'email_address' | 'upi_vpa' | 'pan' | 'aadhaar' | 'url' | 'domain';
  masked_value: string;
  confidence: 'high' | 'medium' | 'low';
  validation_status: string;
  source_location: string;
}

export interface IndicatorItem {
  category: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  name: string;
  description: string;
  evidence?: string | null;
}

export interface LayerDetail {
  name: string;
  status: 'passed' | 'flagged' | 'failed' | 'unverified';
  score_impact: number;
  summary: string;
  data: Record<string, any>;
}

export interface DetectionLayers {
  layer1_lexical: LayerDetail;
  layer2_security: LayerDetail;
  layer3_ml: LayerDetail;
  layer4_threat_intel: LayerDetail;
  layer5_risk_engine: LayerDetail;
  layer6_ai_explanation: LayerDetail;
}

export interface ScanResponse {
  scan_id: string;
  scan_type: 'url' | 'message' | 'email';
  target_preview: string;
  risk_level: 'Low' | 'Medium' | 'High' | 'Critical' | 'Inconclusive';
  risk_score: number;
  verdict: 'Known Malicious' | 'Likely Phishing' | 'Suspicious' | 'No Malicious Indicators Detected' | 'Inconclusive';
  indicators: IndicatorItem[];
  unverified_checks: string[];
  ai_explanation?: string | null;
  ai_available: boolean;
  ai_model?: string | null;
  recommended_actions: string[];
  layers?: DetectionLayers;
  extracted_urls?: Array<{ url: string; suspicious: boolean; indicators: string[] }>;
  suspicious_phrases?: string[];
  extracted_identifiers?: ExtractedIdentifier[];
  created_at: string;
}

export interface ScanHistoryItem {
  id: number;
  scan_id: string;
  scan_type: string;
  target_preview: string;
  risk_level: string;
  risk_score: number;
  verdict: string;
  indicators_count: number;
  summary?: string;
  created_at: string;
  is_masked: boolean;
  details?: any;
}

export interface HistoryStats {
  total_scans: number;
  risk_distribution: {
    Low: number;
    Medium: number;
    High: number;
    Critical: number;
    Inconclusive: number;
  };
  type_distribution: Record<string, number>;
}

export interface HealthStatus {
  status: string;
  timestamp: string;
  version: string;
  database_connected: boolean;
  ollama_available: boolean;
  active_ai_model: string;
  installed_ai_models: string[];
  threat_intel_configured: boolean;
}

export interface SystemSettings {
  ollama_base_url: string;
  active_ollama_model: string;
  fallback_ollama_model: string;
  ollama_running: boolean;
  installed_models: string[];
  threat_intel_configured: boolean;
  mask_history: boolean;
}
