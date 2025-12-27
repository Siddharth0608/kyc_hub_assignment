from typing import Dict, List, Any
from dataclasses import dataclass


@dataclass
class AlertMessage:
    """Initial alert received by manager"""
    alert_id: str
    scenario_code: str
    scenario_name: str
    subject_id: str
    alert_data: dict



@dataclass
class InvestigationRequest:
    """Request to Investigator"""
    alert_id: str
    subject_id: str


@dataclass
class ContextRequest:
    """Request to Context Gatherer"""
    alert_id: str
    subject_id: str


@dataclass
class AdjudicationRequest:
    """Request to Adjudicator with all findings"""
    alert_id: str
    scenario_code: str
    subject_id: str
    investigation_findings: List[Any]
    context_findings: Dict[str, Any]
    alert_details: Dict[str, Any]
    # sop_rules: Dict[str, Any]


@dataclass
class ActionRequest:
    """Request to AEM"""
    alert_id: str
    decision: str
    rationale: str
    action_required: str
    confidence: float


@dataclass
class ContextResponse:
    alert_id : str
    customer_id: str
    name: str
    occupation: str
    employer: str
    declared_income: float
    source_of_funds: str
    risk_rating: str
    account_age_months: int
    account_opened_date: str
    country_of_residence: str
    politically_exposed: bool

@dataclass
class InvestigationResponse:
    alert_id : str
    subject_id : str
    transactions : List[Any]
    transaction_count : int

@dataclass
class AdjudicationResponse:
    alert_id : str
    decision : str
    rationale : str
    action_required : str
    confidence : str

@dataclass
class Transaction:
    """Represents a single transaction"""
    transaction_id: str
    date: str
    amount: float
    type: str
    method: str
    description: str
    counterparty: str
    status: str