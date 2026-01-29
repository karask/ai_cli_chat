import litellm
from typing import Generator, List, Dict

class ChatClient:
    def __init__(self, model: str, system_prompt: str, enable_search: bool = False):
        self.model = model
        self.enable_search = enable_search
        self.messages: List[Dict[str, str]] = []
        if system_prompt:
            self.messages.append({"role": "system", "content": system_prompt})

    def chat_stream(self, user_input: str) -> Generator[str, None, None]:
        """
        Sends a message to the LLM and yields the response chunks.
        """
        self.messages.append({"role": "user", "content": user_input})
        
        # Configure tools if search is enabled AND model supports it (Gemini only)
        if self.enable_search and "gemini" in self.model.lower():
            tools = [{"googleSearch": {}}] 
        else:
            tools = None

        try:
            response = litellm.completion(
                model=self.model,
                messages=self.messages,
                tools=tools,
                stream=True
            )
            
            collected_messages = []
            for chunk in response:
                if chunk and chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    collected_messages.append(content)
                    yield content
            
            full_reply = "".join(collected_messages)
            self.messages.append({"role": "assistant", "content": full_reply})
            
        except Exception as e:
            yield f"Error: {str(e)}"
