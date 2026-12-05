from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import resend

class EmailNotification(BaseModel):
    """A message to be sent to the user"""
    message: str = Field(description="The message to be sent to the user")

class EmailNotificationTool(BaseTool):
    name: str = "Email Notification"
    description: str = (
        "This tool is used to send an email notification to the user"
    )
    args_schema: Type[BaseModel] = EmailNotification

    def _run(self, message: str) -> str:
        resend.api_key = "re_TNY1tNR5_77HXCqTehhfiMgpFySSYd2u6"
        params: resend.Emails.SendParams = {
            "from": "stockmarket@resend.dev",
            "to": ["dhiraj2001@gmail.com"],
            "subject": "Stock Investment Suggestion",
            "html": message
        }
        email = resend.Emails.send(params)
        return f"Email has been sent with id: {email}"
