import os

# AWS Configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

# Model Configuration
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0")

# Knowledge Base Configuration
KNOWLEDGE_BASE_ID = os.getenv("BEDROCK_KNOWLEDGE_BASE_ID", "")

# Inference Configuration
TEMPERATURE = float(os.getenv("BEDROCK_TEMPERATURE", "0.5"))
MAX_TOKENS = int(os.getenv("BEDROCK_MAX_TOKENS", "250"))
TOP_K = int(os.getenv("BEDROCK_TOP_K", "200"))
TOP_P = float(os.getenv("BEDROCK_TOP_P", "0.1"))

# Assistant Configuration
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "WizardBot")
