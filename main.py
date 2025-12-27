import json
import asyncio
from autogen_core import SingleThreadedAgentRuntime, AgentId
from autogen_core.tools import FunctionTool

from llm import get_groq_model
from tools import data_access, sop_tool
from agents import *
from custom_dataclasses import AlertMessage


class AARSystem:
    """Agentic Alert Resolution System"""
    
    def __init__(self):
        self.runtime = SingleThreadedAgentRuntime()
        self.model_client = get_groq_model()
        
    async def setup(self):
        """Register all agents and start runtime"""
        await ManagerAgent.register(
            self.runtime, 
            "manager_agent", 
            lambda: ManagerAgent()
        )
        
        await InvestigatorAgent.register(
            self.runtime, 
            "investigator_agent", 
            lambda: InvestigatorAgent(
                tool=FunctionTool(
                    data_access.get_transaction_details,
                    description="Fetch historical transaction data"
                )
            )
        )
        
        await ContextGathererAgent.register(
            self.runtime, 
            "context_gatherer_agent", 
            lambda: ContextGathererAgent(
                tool=FunctionTool(
                    data_access.get_kyc_details,
                    description="Fetch customer KYC profile"
                )
            )
        )
        
        await AdjudicatorAgent.register(
            self.runtime, 
            "adjudicator_agent", 
            lambda: AdjudicatorAgent(
                tool=FunctionTool(
                    sop_tool.get_sop_rule,
                    description="Fetch SOP rules for alert type"
                ),
                model_client=self.model_client
            )
        )
        
        await AEMAgent.register(
            self.runtime, 
            "AEM_agent", 
            lambda: AEMAgent()
        )

        self.runtime.start()

    async def process_alert(self, alert):
        """Send alert to manager agent for processing"""
        message_id = AgentId("manager_agent", "default")
        
        await self.runtime.send_message(
            AlertMessage(
                alert_id=alert['alert_id'],
                scenario_code= alert['scenario_code'],
                scenario_name=alert['scenario_name'],
                subject_id=alert['subject_id'],
                alert_data=alert['transaction_details']
            ),
            message_id
        )


def load_alerts():
    """Load all alerts from JSON file"""
    with open("data/alerts.json", "r") as file:
        data = json.load(file)
    return data['alerts']


def display_menu(alerts):
    """Display alert selection menu"""
    print("\n" + "="*80)
    print("AGENTIC ALERT RESOLUTION SYSTEM")
    print("="*80)
    print("\nAvailable Alerts:")
    print("-"*80)
    
    for idx, alert in enumerate(alerts):
        print(f"{idx}. {alert['alert_id']} - {alert['scenario_name']}")
        print(f"   Subject: {alert['subject_id']} | Priority: {alert['priority']}")
    
    print("-"*80)


async def main():
    """Main entry point with CLI interface"""
    alerts = load_alerts()
    
    while True:
        display_menu(alerts)
        
        try:
            choice = input("\nSelect alert to process (0-4) or 'q' to quit: ").strip()
            
            if choice.lower() == 'q':
                print("\nExiting system...")
                break
            
            index = int(choice)
            
            if 0 <= index < len(alerts):
                selected_alert = alerts[index]
                print(f"\nProcessing Alert: {selected_alert['alert_id']}")
                print("="*80)
                
                # Initialize and run system
                system = AARSystem()
                await system.setup()
                await system.process_alert(selected_alert)
                
                print("\n" + "="*80)
                print("Alert processing complete. Ready for next alert.")
                print("="*80)
            else:
                print(f"\nInvalid selection. Please choose 0-{len(alerts)-1}")
                
        except ValueError:
            print("\nInvalid input. Please enter a number (0-4) or 'q' to quit.")
        except KeyboardInterrupt:
            print("\n\nExiting system...")
            break
        except Exception as e:
            print(f"\nError occurred: {e}")
            print("Please try again.")


if __name__ == "__main__":
    asyncio.run(main())