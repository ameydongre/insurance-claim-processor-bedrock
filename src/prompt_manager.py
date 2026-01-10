import json
import os
from datetime import datetime

class PromptTemplateManager:
    VERSION = "1.0.0"

    def __init__(self, config_path='config/prompts.json'):
        self.config_path = config_path
        self.templates = self._load_templates()
        self.usage_log = []

    def _load_templates(self):
        """Load templates from config file or use defaults"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return json.load(f)

        # Default templates
        return {
            "extract_info": {
                "version": "1.0",
                "template": """Extract the following information from this insurance claim document:
- Claimant Name
- Policy Number
- Incident Date
- Claim Amount
- Incident Description

Document:
{document_text}

Return ONLY a valid JSON object with these exact keys: claimant_name, policy_number, incident_date, claim_amount, incident_description""",
                "model_recommended": "claude-3-5-sonnet"
            },
            "generate_summary": {
                "version": "1.0",
                "template": """Based on this extracted claim information:
{extracted_info}

Generate a concise 2-3 sentence summary of the insurance claim.""",
                "model_recommended": "claude-3-haiku"
            }
        }

    def get_prompt(self, template_name, **kwargs):
        template_config = self.templates.get(template_name)
        if not template_config:
            raise ValueError(f"Template {template_name} not found")

        # Log usage for operational insights
        self.usage_log.append({
            "template": template_name,
            "timestamp": datetime.utcnow().isoformat(),
            "version": template_config.get("version")
        })

        return template_config["template"].format(**kwargs)

    def get_recommended_model(self, template_name):
        """Return recommended model for template (Cost Optimization)"""
        return self.templates.get(template_name, {}).get("model_recommended")
