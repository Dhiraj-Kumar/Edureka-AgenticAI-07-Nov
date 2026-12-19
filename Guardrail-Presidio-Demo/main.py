import re
from dotenv import load_dotenv

from langchain_openrouter import ChatOpenRouter

from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

from pydantic import BaseModel, Field
from typing import Literal

from guardrails import Guard
from guardrails.validators import (
    Validator,
    PassResult,
    FailResult,
    register_validator
)

# Step 1. Presidio - Detect and Anonymize PII
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()


def mask_pii(text):

    results = analyzer.analyze(
        text=text,
        entities=["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER"],
        language="en"
    )

    operators = {
        "PERSON": OperatorConfig(
            "replace", {"new_value": "<PERSON>"}
        ),
        "EMAIL_ADDRESS": OperatorConfig(
            "replace", {"new_value": "<EMAIL>"}
        ),
        "PHONE_NUMBER": OperatorConfig(
            "replace", {"new_value": "<PHONE>"}
        )
    }

    anonymized = anonymizer.anonymize(
        text=text,
        analyzer_results=results,
        operators=operators
    )

    print("\nDetected PII:")
    for result in results:
        print(
            result.entity_type,
            "->",
            text[result.start:result.end]
        )

    return anonymized.text

# Step 2. Model Configuration - Call LLM through Openrouter
load_dotenv()

llm = ChatOpenRouter(
    model="gpt-4.1-mini"
)

def get_ticket_summary(text):
    prompt = f"""
    You are an IT support ticket classifier.
    Analyze the following ticket and return a JSON object:
    {{
        "category": "account, hardware, network, software or other",
        "summary": "Brief summary of the issue"
    }}

    Preserve all PII placeholders exactly as provided.

    Ticket:
    {text}
    """
    response = llm.invoke(prompt)
    return response.content

# Step 3. Guardrails AI - Detecting and Mitigating PII Leaks
@register_validator(name="no-pii-leak", data_type="string")
class NoPIILeak(Validator):

    def validate(self, value, metadata):

        patterns = [
            r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}",
            r"\b(?:\+?\d[\d\- ]{7,}\d)\b"
        ]

        fixed_value = value

        for pattern in patterns:
            fixed_value = re.sub(
                pattern,
                "<REDACTED>",
                fixed_value
            )

        if fixed_value != value:
            return FailResult(
                error_message="PII detected in LLM response!",
                fix_value=fixed_value
            )

        return PassResult()

# Step 4. Define Structured Output

class TicketSummary(BaseModel):
    category: Literal[
        "account",
        "hardware",
        "network",
        "software",
        "other"
    ]

    summary: str = Field(
        validators=[NoPIILeak(on_fail="fix")]
    )

# Step 5. Final Execution

ticket = """
Hi, I am John Carter.
My email is john.carter@example.com.
My phone number is +1-415-555-0192.
My laptop is not connecting to the VPN.
"""

print("\nOriginal Ticket:")
print(ticket)

# Presidio masks PII
redacted_ticket = mask_pii(ticket)

print("\nRedacted Ticket:")
print(redacted_ticket)

# LLM processes redacted ticket
raw_response = get_ticket_summary(redacted_ticket)

print("\nRaw LLM Response:")
print(raw_response)

# Guardrails validates the response
guard = Guard.for_pydantic(
    output_class=TicketSummary
)

result = guard.parse(llm_output=raw_response)

print("\nGuardrails Validated Output:")
print(result.validated_output)