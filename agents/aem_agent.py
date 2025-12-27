from autogen_core import MessageContext, RoutedAgent, message_handler
from custom_dataclasses import ActionRequest


class AEMAgent(RoutedAgent):
    """
    Action Execution Module - Final component that executes actions
    based on adjudication decisions (SAR prep, RFI, IVR, etc.)
    """
    
    def __init__(self, description: str = "AEM Agent"):
        super().__init__(description)
    
    @message_handler
    async def handle_action_request(
        self, 
        message: ActionRequest, 
        ctx: MessageContext
    ) -> None:
        """Route to appropriate action handler based on decision"""
        
        print(f"\n{'='*80}")
        print(f"AEM: Executing Action for Alert {message.alert_id}")
        print(f"{'='*80}\n")
        
        action = message.action_required
        
        # Route to specific action executor
        if action == "SAR_PREP":
            self._execute_sar_prep(message)
        elif action == "BLOCK":
            self._execute_block_and_sar(message)
        elif action == "CLOSE":
            self._execute_close(message)
        elif action == "RFI":
            self._execute_rfi(message)
        elif action == "IVR":
            self._execute_ivr(message)
        else:
            print(f"Unknown action: {action}")
            self._execute_manual_review(message)
        
        print(f"\n{'='*80}")
        print(f"AEM: Alert {message.alert_id} Processing Complete")
        print(f"{'='*80}\n")
    
    def _execute_sar_prep(self, message: ActionRequest) -> None:
        """Execute SAR preparation workflow"""
        print(f"Action Executed: SAR Preparer Module Activated")
        print(f"Case ID: {message.alert_id}")
        print(f"Status: Pre-populated and routed to Human Queue")
        print(f"Confidence: {message.confidence * 100:.1f}%")
        print(f"\nSAR Draft Preview:")
        print(f"----------------------------------------")
        print(f"Alert ID: {message.alert_id}")
        print(f"Decision: {message.decision}")
        print(f"Rationale: {message.rationale}")
        print(f"Recommended Action: File Suspicious Activity Report")
        print(f"Analyst Review Required: YES")
        print(f"----------------------------------------")
    
    def _execute_block_and_sar(self, message: ActionRequest) -> None:
        """Execute transaction block and SAR preparation"""
        print(f"Action Executed: TRANSACTION BLOCKED")
        print(f"Transaction associated with Alert {message.alert_id} has been BLOCKED")
        print(f"Reason: {message.decision}")
        print(f"\nAction Executed: SAR Preparer Module Activated")
        print(f"Case ID: {message.alert_id}")
        print(f"Priority: HIGH - Routed to Compliance Team")
        print(f"Rationale: {message.rationale}")
    
    def _execute_close(self, message: ActionRequest) -> None:
        """Execute alert closure as false positive"""
        print(f"Action Executed: Alert CLOSED as False Positive")
        print(f"Alert ID: {message.alert_id}")
        print(f"Confidence: {message.confidence * 100:.1f}%")
        print(f"\nClosure Note:")
        print(f"----------------------------------------")
        print(f"{message.rationale}")
        print(f"Investigation confirmed legitimate activity.")
        print(f"No further action required.")
        print(f"----------------------------------------")
    
    def _execute_rfi(self, message: ActionRequest) -> None:
        """Execute Request for Information via email"""
        print(f"Action Executed: RFI via Email")
        print(f"Drafted message for Customer requesting Source of Funds.")
        print(f"\nEmail Draft:")
        print(f"----------------------------------------")
        print(f"Subject: Request for Additional Information - Account Activity")
        print(f"")
        print(f"Dear Valued Customer,")
        print(f"")
        print(f"We have noticed recent activity on your account and require")
        print(f"additional information to complete our review:")
        print(f"")
        print(f"- Source of funds for recent transactions")
        print(f"- Business purpose of the transactions")
        print(f"- Expected frequency of similar transactions")
        print(f"")
        print(f"Reason: {message.rationale}")
        print(f"")
        print(f"Please respond within 5 business days.")
        print(f"----------------------------------------")
        print(f"Status: Email queued for delivery")
    
    def _execute_ivr(self, message: ActionRequest) -> None:
        """Execute IVR call initiation"""
        print(f"Action Executed: IVR Call Initiated")
        print(f"Script ID 3 used for simple verification.")
        print(f"Awaiting Customer Response...")
        print(f"\nIVR Script Preview:")
        print(f"----------------------------------------")
        print(f"'Hello, this is an automated call from your bank.'")
        print(f"'We noticed recent activity on your account.'")
        print(f"'Please press 1 to confirm this activity was authorized by you.'")
        print(f"'Press 2 to speak with a representative.'")
        print(f"----------------------------------------")
        print(f"Reason: {message.rationale}")
        print(f"Status: Awaiting Customer Response...")
        print(f"Timeout: 48 hours")
    
    def _execute_manual_review(self, message: ActionRequest) -> None:
        """Execute routing to manual review queue"""
        print(f"Action Executed: Routed to MANUAL REVIEW")
        print(f"Alert ID: {message.alert_id}")
        print(f"Reason: {message.rationale}")
        print(f"Status: Queued for human analyst review")