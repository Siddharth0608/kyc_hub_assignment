import json
from typing import Dict

async def get_sop_rule(alert_id : str) -> Dict:
    """Fetch SOP rule for a specific alert type"""
    with open("data/SOP.json", 'r') as file:
        data = json.load(file)
    
    # Fixed: correct path access
    if alert_id in data['sop_rules']:
        return data['sop_rules'][alert_id]
    
    return {'error': f"SOP rule not found for alert: {alert_id}"}