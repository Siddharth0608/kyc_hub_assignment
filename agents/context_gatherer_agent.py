from autogen_core import MessageContext, AgentId, RoutedAgent, message_handler
from autogen_core.tools import Tool
from custom_dataclasses import ContextRequest, ContextResponse


class ContextGathererAgent(RoutedAgent):
    """
    Context Gatherer Agent - Spoke component that retrieves customer
    KYC profiles and account information for alert investigation
    """
    
    def __init__(self, description: str = "Context Gatherer Agent", tool: Tool = None):
        super().__init__(description)
        self._tool = tool
    
    @message_handler
    async def handle_context_request(
        self, 
        message: ContextRequest, 
        ctx: MessageContext
    ) -> None:
        """Query KYC database and return profile to Manager"""
        print(f"\n" + "-"*80)
        print(f"CONTEXT GATHERER: Processing request for customer {message.subject_id}")
        print("-"*80)
        
        # Execute KYC database query via tool
        if self._tool:
            print(f"Querying KYC database...")
            tool_result = await self._tool.run_json(
                args={"customer_id": message.subject_id}, 
                cancellation_token=ctx
            )
            print(f"Retrieved profile for: {tool_result['name']}")
            print(f"Occupation: {tool_result['occupation']}")
            print(f"Risk Rating: {tool_result['risk_rating']}")
        
        print(f"Profile retrieval complete. Returning to Manager.")
        print("-"*80)
        
        # Package KYC data for response
        result = ContextResponse(
            alert_id=message.alert_id,
            customer_id=tool_result["customer_id"],
            name=tool_result["name"],
            occupation=tool_result["occupation"],
            employer=tool_result["employer"],
            declared_income=tool_result["declared_income"],
            source_of_funds=tool_result["source_of_funds"],
            risk_rating=tool_result["risk_rating"],
            account_age_months=tool_result["account_age_months"],
            account_opened_date=tool_result["account_opened_date"],
            country_of_residence=tool_result["country_of_residence"],
            politically_exposed=tool_result["politically_exposed"]
        )
        
        await self.send_message(result, recipient=AgentId("manager_agent", "default"))