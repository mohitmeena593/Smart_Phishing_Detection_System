from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class UrlScanRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=4096, description="The URL to scan for phishing indicators")
    deep_check: bool = Field(True, description="Perform DNS, SSL, and redirect verification")


class MessageScanRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=20000, description="SMS, WhatsApp, or chat message text to inspect")
    sender_info: Optional[str] = Field(None, max_length=256, description="Optional sender name, phone number, or handle")


class EmailScanRequest(BaseModel):
    subject: str = Field(..., max_length=512, description="Email subject line")
    sender: str = Field(..., max_length=256, description="Sender email address (e.g., support@service.com)")
    display_name: Optional[str] = Field(None, max_length=256, description="Sender display name (e.g., 'PayPal Support')")
    reply_to: Optional[str] = Field(None, max_length=256, description="Reply-To header email address")
    body: str = Field(..., min_length=1, max_length=50000, description="Email body text or plain content")
    raw_headers: Optional[str] = Field(None, max_length=50000, description="Optional raw email headers for SPF/DKIM/DMARC analysis")


class SettingsUpdateRequest(BaseModel):
    ollama_model: Optional[str] = Field(None, description="Selected Ollama model name, e.g. llama3.2:3b or phi3:mini")
    ollama_base_url: Optional[str] = Field(None, description="Ollama server URL")
    mask_history: Optional[bool] = Field(None, description="Default privacy masking for scan history")


class IndicatorItem(BaseModel):
    category: str
    severity: str  # low, medium, high, critical
    name: str
    description: str
    evidence: Optional[str] = None


class LayerDetail(BaseModel):
    name: str
    status: str  # passed, flagged, failed, unverified
    score_impact: float
    summary: str
    data: Dict[str, Any] = Field(default_factory=dict)


class DetectionLayers(BaseModel):
    layer1_lexical: LayerDetail
    layer2_security: LayerDetail
    layer3_ml: LayerDetail
    layer4_threat_intel: LayerDetail
    layer5_risk_engine: LayerDetail
    layer6_ai_explanation: LayerDetail


class ScanResponse(BaseModel):
    scan_id: str
    scan_type: str  # url, message, email
    target_preview: str
    risk_level: str  # Low, Medium, High, Critical, Inconclusive
    risk_score: float  # 0.0 - 100.0
    verdict: str  # Known Malicious, Likely Phishing, Suspicious, No Malicious Indicators Detected, Inconclusive
    indicators: List[IndicatorItem]
    unverified_checks: List[str]
    ai_explanation: Optional[str] = None
    ai_available: bool = False
    ai_model: Optional[str] = None
    recommended_actions: List[str]
    layers: DetectionLayers
    created_at: str


class ScanHistoryItem(BaseModel):
    id: int
    scan_id: str
    scan_type: str
    target_preview: str
    risk_level: str
    risk_score: float
    verdict: str
    indicators_count: int
    summary: Optional[str] = None
    created_at: str
    is_masked: bool
    details: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    database_connected: bool
    ollama_available: bool
    installed_models: List[str]
    active_model: str
    threat_intel_configured: bool
