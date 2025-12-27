from autogen_core import MessageContext, RoutedAgent, message_handler, AgentId
from autogen_core.tools import Tool
from custom_dataclasses import InvestigationResponse, InvestigationRequest


class InvestigatorAgent(RoutedAgent):
    """
    Investigator Agent - Spoke component that retrieves and analyzes
    historical transaction patterns for alert investigation
    """
    
    def __init__(self, description: str = "Investigator Agent", tool: Tool = None):
        super().__init__(description)
        self._tool = tool
    
    @message_handler
    async def handle_investigation_request(
        self, 
        message: InvestigationRequest, 
        ctx: MessageContext
    ) -> None:
        """Query transaction database and return findings to Manager"""
        print(f"\n" + "-"*80)
        print(f"INVESTIGATOR: Processing request for customer {message.subject_id}")
        print("-"*80)
        
        # Execute database query via tool
        if self._tool:
            print(f"Querying transaction database...")
            tool_result = await self._tool.run_json(
                args={"customer_id": message.subject_id}, 
                cancellation_token=ctx
            )
            print(f"Retrieved {len(tool_result)} historical transactions")
        
        # Format transaction data for response
        transactions_list = []
        for txn in tool_result:
            transactions_list.append({
                "transaction_id": txn.transaction_id,
                "date": txn.date,
                "amount": txn.amount,
                "type": txn.type,
                "method": txn.method,
                "description": txn.description,
                "counterparty": txn.counterparty
            })
        
        print(f"Analysis complete. Returning findings to Manager.")
        print("-"*80)
        
        # Package and send results
        response = InvestigationResponse(
            alert_id=message.alert_id,
            subject_id=message.subject_id,
            transactions=transactions_list,
            transaction_count=len(transactions_list)
        )
        
        await self.send_message(response, recipient=AgentId("manager_agent", "default"))