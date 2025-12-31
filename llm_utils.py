import os
import yaml
from abc import ABC, abstractmethod
import google.generativeai as genai
from openai import OpenAI
import dashscope

class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt):
        pass

class OpenAIProvider(LLMProvider):
    def __init__(self, api_key, model_name, base_url=None):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model_name = model_name

    def generate(self, prompt):
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error calling OpenAI: {e}"

class GeminiProvider(LLMProvider):
    def __init__(self, api_key, model_name):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    def generate(self, prompt):
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error calling Gemini: {e}"

class QwenProvider(LLMProvider):
    def __init__(self, api_key, model_name):
        dashscope.api_key = api_key
        self.model_name = model_name

    def generate(self, prompt):
        try:
            response = dashscope.Generation.call(
                model=self.model_name,
                prompt=prompt
            )
            if response.status_code == 200:
                return response.output.text
            else:
                return f"Error calling Qwen: {response.code} - {response.message}"
        except Exception as e:
            return f"Error calling Qwen: {e}"

class MockProvider(LLMProvider):
    def generate(self, prompt):
        # 模拟多表无条件全表导出
        # 假设用户输入: "导出 users 和 orders 的所有数据"
        return '[{"table": "users", "condition": "1=1"}, {"table": "orders", "condition": "1=1"}]'

class LLMFactory:
    @staticmethod
    def create_llm(config_path="config.yaml"):
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
            
        llm_conf = config.get('llm', {})
        provider = llm_conf.get('provider', 'openai').lower()
        api_key = llm_conf.get('api_key')
        model_name = llm_conf.get('model_name')
        base_url = llm_conf.get('base_url')

        if provider == 'openai':
            return OpenAIProvider(api_key, model_name, base_url)
        elif provider == 'gemini':
            return GeminiProvider(api_key, model_name)
        elif provider == 'qwen':
            return QwenProvider(api_key, model_name)
        elif provider == 'mock':
            return MockProvider()
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
