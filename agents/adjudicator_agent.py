from autogen_core import MessageContext, RoutedAgent, message_handler, AgentId
from autogen_core.tools import Tool
from autogen_core.models import SystemMessage, UserMessage
from typing import Dict
import json
from custom_dataclasses import AdjudicationRequest, AdjudicationResponse


class AdjudicatorAgent(RoutedAgent):
    """
    Adjudicator Agent - Spoke component that analyzes all investigation
    findings and makes resolution decisions using LLM and SOP rules
    """
    
    def __init__(
        self, 
        description: str = "Adjudicator Agent",
        model_client=None,
        tool: Tool = None
    ):
        super().__init__(description)
        self._model_client = model_client
        self._tool = tool
    
    @message_handler
    async def handle_adjudication_request(
        self, 
        message: AdjudicationRequest, 
        ctx: MessageContext
    ) -> None:
        """Analyze all findings and make resolution decision"""
        print(f"\n" + "="*80)
        print(f"ADJUDICATOR: Analyzing alert {message.alert_id}")
        print(f"Scenario: {message.scenario_code}")
        print("="*80)
        
        # Retrieve SOP rules for this alert type
        if self._tool:
            tool_result = await self._tool.run_json(
                args={"alert_id": message.alert_id}, 
                cancellation_token=ctx
            )
            sop_rules = tool_result

        # Prepare prompts for LLM analysis
        system_prompt = self._create_system_prompt()
        user_prompt = self._create_user_prompt(message, sop_rules)
        
        print(f"Calling LLM for decision...")
        
        # Attempt LLM-based decision
        if self._model_client:
            try:
                response = await self._model_client.create(
                    messages=[
                        SystemMessage(content=system_prompt), 
                        UserMessage(content=user_prompt, source="default")
                    ],
                    json_output=True
                )
                
                decision_text = response.content
                print(f"LLM Response received")
            except Exception as e:
                print(f"LLM error: {e}, using fallback logic")
                decision_text = self._fallback_decision(message, sop_rules)
        else:
            print(f"No LLM client available, using rule-based fallback")
            decision_text = self._fallback_decision(message, sop_rules)
        
        # Parse and validate decision
        decision_data = self._parse_decision(decision_text, message)
        
        print(f"\nDecision: {decision_data['decision']}")
        print(f"Action: {decision_data['action_required']}")
        print(f"Confidence: {decision_data['confidence']*100:.0f}%")
        print("="*80)
        
        # Send decision back to Manager
        result = AdjudicationResponse(
            alert_id=message.alert_id,
            decision=decision_data["decision"],
            rationale=decision_data["rationale"],
            action_required=decision_data["action_required"],
            confidence=decision_data["confidence"]
        )
        
        await self.send_message(result, recipient=AgentId("manager_agent", "default"))
    
    def _create_system_prompt(self) -> str:
        """Generate system prompt for LLM with decision guidelines"""
        return """You are an expert AML analyst making alert resolution decisions.

                Your task is to analyze alerts and make one of these decisions:
                - ESCALATE_SAR_PREP: Escalate for Suspicious Activity Report preparation
                - ESCALATE_BLOCK_AND_SAR: Block transaction and escalate for SAR
                - CLOSE_FALSE_POSITIVE: Close as false positive
                - RFI_REQUEST_INFORMATION: Request more information from customer via email
                - RFI_IVR_CALL: Call customer for verification

                You will receive:
                1. Alert details
                2. Transaction history
                3. KYC profile
                4. SOP rules for this scenario

                Analyze all data and apply the SOP rules STRICTLY to make a decision.

                IMPORTANT: Follow the SOP rules exactly. Look at the decision_rules section and apply the logic.

                Respond in JSON format ONLY:
                {
                    "decision": "ESCALATE_SAR_PREP",
                    "rationale": "Clear explanation of why based on SOP rules",
                    "action_required": "SAR_PREP",
                    "confidence": 0.95
                }"""
    
    def _create_user_prompt(self, message: AdjudicationRequest, sop_rules: Dict) -> str:
        """Generate user prompt with all investigation context"""
        return f"""
                ALERT ID: {message.alert_id}
                SCENARIO: {message.scenario_code}
                CUSTOMER: {message.subject_id}

                === ALERT DETAILS ===
                {message.alert_details}

                === TRANSACTION HISTORY ===
                {message.investigation_findings}

                === KYC PROFILE ===
                {message.context_findings}

                === SOP RULES FOR THIS SCENARIO ===
                {sop_rules}

                Based on the above information and SOP rules, make your decision.
                Apply the decision_rules from the SOP strictly.
                Return ONLY valid JSON with no additional text.
                """
    
    def _parse_decision(self, decision_text: str, message: AdjudicationRequest) -> Dict:
        """Parse and validate LLM response"""
        try:
            decision = json.loads(decision_text)
            
            required_fields = ["decision", "rationale", "action_required", "confidence"]
            if all(field in decision for field in required_fields):
                return decision
            else:
                raise ValueError("Missing required fields in decision")
                
        except Exception as e:
            print(f"Failed to parse LLM response: {e}")
            print(f"Using fallback decision logic")
            return self._fallback_decision_dict(message)
    
    def _fallback_decision(self, message: AdjudicationRequest, sop_rules: Dict) -> str:
        """Generate fallback rule-based decision as JSON string"""
        return json.dumps({
            "decision": "ESCALATE_SAR_PREP",
            "rationale": "Rule-based fallback decision due to LLM unavailability",
            "action_required": "SAR_PREP",
            "confidence": 0.75
        })
    
    def _fallback_decision_dict(self, message: AdjudicationRequest) -> Dict:
        """Generate fallback rule-based decision as dictionary"""
        return {
            "decision": "ESCALATE_SAR_PREP",
            "rationale": "Rule-based fallback decision due to parsing error",
            "action_required": "SAR_PREP",
            "confidence": 0.75
        }