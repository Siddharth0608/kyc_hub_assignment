from autogen_core import MessageContext, RoutedAgent, message_handler, AgentId
from typing import Dict, Any
from custom_dataclasses import *


class ManagerAgent(RoutedAgent):
    """
    Orchestrator Agent - Hub component that routes alerts to specialized spoke agents
    and coordinates the investigation workflow
    """
    
    def __init__(self, description: str = "Manager Agent"):
        super().__init__(description)
        self.active_investigations: Dict[str, Dict[str, Any]] = {}
        
        # Define which agents are needed for each scenario
        self.scenario_requirements = {
            "VELOCITY_SPIKE": {"needs_investigation": True, "needs_context": True},
            "BELOW_THRESHOLD_STRUCTURING": {"needs_investigation": True, "needs_context": True},
            "KYC_INCONSISTENCY": {"needs_investigation": True, "needs_context": True},
            "SANCTIONS_LIST_HIT": {"needs_investigation": True, "needs_context": True},
            "DORMANT_ACCOUNT_ACTIVATION": {"needs_investigation": True, "needs_context": True}
        }
    
    @message_handler
    async def handle_alert(self, message: AlertMessage, ctx: MessageContext) -> None:
        """Receive new alert and initiate investigation workflow"""
        print("\n" + "="*80)
        print(f"MANAGER: Received Alert {message.alert_id}")
        print(f"Scenario: {message.scenario_name}")
        print(f"Subject: {message.subject_id}")
        print("="*80)
        
        # Track this investigation
        self.active_investigations[message.alert_id] = {
            "alert_data": message.alert_data,
            "scenario_name": message.scenario_name,
            "subject_id": message.subject_id,
            "investigation_result": None,
            "context_result": None,
            "investigation_complete": False,
            "context_complete": False
        }
        
        requirements = self.scenario_requirements.get(message.scenario_name, {})
        
        # Route to Investigator for transaction history
        if requirements.get("needs_investigation", True):
            print(f"\n>> Routing to Investigator Agent...")
            inv_request = InvestigationRequest(
                alert_id=message.alert_id,
                subject_id=message.subject_id
            )
            await self.send_message(inv_request, recipient=AgentId("investigator_agent", "default"))
        else:
            self.active_investigations[message.alert_id]["investigation_result"] = {"skipped": True}
            self.active_investigations[message.alert_id]["investigation_complete"] = True

        # Route to Context Gatherer for KYC profile
        if requirements.get("needs_context", True):
            print(f">> Routing to Context Gatherer Agent...")
            con_request = ContextRequest(
                alert_id=message.alert_id,
                subject_id=message.subject_id
            )
            await self.send_message(con_request, recipient=AgentId("context_gatherer_agent", "default"))
        else:
            self.active_investigations[message.alert_id]["context_result"] = {"skipped": True}
            self.active_investigations[message.alert_id]["context_complete"] = True
    
    @message_handler
    async def handle_investigation_result(self, message: InvestigationResponse, ctx: MessageContext) -> None:
        """Process transaction history results from Investigator"""
        alert_id = message.alert_id
        print(f"\n[OK] MANAGER: Received transaction data for {alert_id}")
        
        if alert_id in self.active_investigations:
            self.active_investigations[alert_id]["investigation_result"] = message
            self.active_investigations[alert_id]["investigation_complete"] = True
            
            await self._check_and_adjudicate(alert_id, ctx)
    
    @message_handler
    async def handle_context_result(self, message: ContextResponse, ctx: MessageContext) -> None:
        """Process KYC profile results from Context Gatherer"""
        alert_id = message.alert_id
        print(f"[OK] MANAGER: Received KYC data for {alert_id}")
        
        if alert_id in self.active_investigations:
            self.active_investigations[alert_id]["context_result"] = message
            self.active_investigations[alert_id]["context_complete"] = True
            
            await self._check_and_adjudicate(alert_id, ctx)
    
    async def _check_and_adjudicate(self, alert_id: str, ctx: MessageContext) -> None:
        """Check if all required data is collected, then route to Adjudicator"""
        investigation = self.active_investigations.get(alert_id)
        
        if not investigation:
            return
        
        inv_done = investigation.get("investigation_complete", False)
        ctx_done = investigation.get("context_complete", False)
        
        # Both results ready - send to Adjudicator
        if inv_done and ctx_done:
            print(f"\n>> MANAGER: All data collected for {alert_id}")
            print(f">> Routing to Adjudicator Agent for decision...")
            await self._request_adjudication(alert_id, ctx)
    
    async def _request_adjudication(self, alert_id: str, ctx: MessageContext) -> None:
        """Package all findings and send to Adjudicator"""
        investigation = self.active_investigations[alert_id]
        
        adj_request = AdjudicationRequest(
            alert_id=alert_id,
            scenario_code=investigation["scenario_name"],
            subject_id=investigation["subject_id"],
            investigation_findings=investigation["investigation_result"],
            context_findings=investigation["context_result"],
            alert_details=investigation["alert_data"]
        )
        
        await self.send_message(adj_request, recipient=AgentId("adjudicator_agent", "default"))
    
    @message_handler
    async def handle_adjudication_result(self, message: AdjudicationResponse, ctx: MessageContext) -> None:
        """Process decision from Adjudicator and route to AEM for action execution"""
        alert_id = message.alert_id
        print(f"\n[OK] MANAGER: Received decision for {alert_id}")
        print(f"Decision: {message.decision}")
        print(f"Action Required: {message.action_required}")
        
        # Route to AEM for execution
        action_request = ActionRequest(
            alert_id=alert_id,
            decision=message.decision,
            rationale=message.rationale,
            action_required=message.action_required,
            confidence=message.confidence
        )
        
        await self.send_message(action_request, recipient=AgentId("AEM_agent", "default"))
        
        # Clean up completed investigation
        if alert_id in self.active_investigations:
            del self.active_investigations[alert_id]