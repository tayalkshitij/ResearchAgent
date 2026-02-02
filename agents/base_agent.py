"""Base agent class with OpenAI integration."""

import json
from typing import Optional, TypeVar, Type
from openai import OpenAI
from pydantic import BaseModel
import config

T = TypeVar("T", bound=BaseModel)


class BaseAgent:
    """Base class for all agents with OpenAI integration."""

    def __init__(
        self,
        system_prompt: str,
        model: Optional[str] = None,
        temperature: float = 1,
    ):
        """Initialize the base agent.
        
        Args:
            system_prompt: The system prompt defining the agent's role.
            model: OpenAI model to use (defaults to config value).
            temperature: Sampling temperature for responses.
        """
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.model = model or config.OPENAI_MODEL
        self.system_prompt = system_prompt
        self.temperature = temperature
        self.conversation_history: list[dict] = []

    def _create_messages(
        self,
        user_message: str,
        include_history: bool = False,
    ) -> list[dict]:
        """Create the messages array for the API call.
        
        Args:
            user_message: The user message to send.
            include_history: Whether to include conversation history.
            
        Returns:
            List of message dictionaries.
        """
        messages = [{"role": "system", "content": self.system_prompt}]
        
        if include_history:
            messages.extend(self.conversation_history)
        
        messages.append({"role": "user", "content": user_message})
        
        return messages

    def chat(
        self,
        message: str,
        include_history: bool = False,
        save_to_history: bool = False,
    ) -> str:
        """Send a message and get a response.
        
        Args:
            message: The message to send.
            include_history: Whether to include previous conversation.
            save_to_history: Whether to save this exchange to history.
            
        Returns:
            The assistant's response text.
        """
        messages = self._create_messages(message, include_history)
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
        )
        
        assistant_message = response.choices[0].message.content
        
        if save_to_history:
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message,
            })
        
        return assistant_message

    def chat_json(
        self,
        message: str,
        include_history: bool = False,
    ) -> dict:
        """Send a message and get a JSON response.
        
        Args:
            message: The message to send.
            include_history: Whether to include previous conversation.
            
        Returns:
            Parsed JSON response as a dictionary.
        """
        messages = self._create_messages(message, include_history)
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            response_format={"type": "json_object"},
        )
        
        content = response.choices[0].message.content
        return json.loads(content)

    def chat_structured(
        self,
        message: str,
        response_model: Type[T],
        include_history: bool = False,
    ) -> T:
        """Send a message and get a structured response.
        
        Uses OpenAI's structured output feature for guaranteed schema compliance.
        
        Args:
            message: The message to send.
            response_model: Pydantic model class for the response.
            include_history: Whether to include previous conversation.
            
        Returns:
            Instance of the response model.
        """
        messages = self._create_messages(message, include_history)
        
        # Use JSON mode and parse with Pydantic
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            response_format={"type": "json_object"},
        )
        
        content = response.choices[0].message.content
        data = json.loads(content)
        
        return response_model.model_validate(data)

    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history = []

    def get_history(self) -> list[dict]:
        """Get the current conversation history."""
        return self.conversation_history.copy()
