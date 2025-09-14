import requests
import json
import re
from threading import Event

class OllamaClient: 
    """每一个实例对应一轮对话"""
    def __init__(
            self, 
            host="localhost", 
            port="11434", 
            model="qwen3:4b-instruct", 
            keep_alive=300,
            think=False, 
            temperature=0.6, 
            num_ctx=4096,
            top_p=0.8,
            top_k=20,
            repeat_penalty=1,
            is_default_options=True,
            clean_markdown=False,
            stop_event=Event(),
            stop_event2=Event(),
            ):
        self.url = "http://" + host + ":" + port + "/api/chat"
        self.model = model
        self.keep_alive = keep_alive
        self.think = think
        if is_default_options:
            self.options = {
                "temperature": temperature,
                "num_ctx": num_ctx,
            }
        else:
            self.options = {
                "temperature": temperature,
                "num_ctx": num_ctx,
                "top_p": top_p,
                "top_k": top_k,
                "repeat_penalty": repeat_penalty,
                }
        self.clean_markdown = clean_markdown
        self.history = []
        self.stop_event = stop_event
        self.stop_event2 = stop_event2

    def _clean_markdown(self, text):
        """清除文本中所有的#、-、`、*符号"""
        # 使用正则表达式匹配四个符号中的任意一个，并用空字符串替换
        # [\#\-`\*] 表示匹配这四个符号中的任意一个
        # re.UNICODE 确保匹配所有编码的对应符号
        cleaned_text = re.sub(r'[\#\-`\*]', '', text, flags=re.UNICODE)
        return cleaned_text

    def _stream_response(self, message, add_history=False):
        """流式响应生成器,还能把asstant回答加入上下文"""
        data = {
            "model": self.model,
            "keep_alive": self.keep_alive,
            "messages": message,
        "stream": True,
        "think": self.think,
        "options": self.options,
        }
        with requests.post(self.url, json=data, stream=True) as response:
            assistant_content = ''
            for line in response.iter_lines():
                # 通常情况下不会有空行，如果网络不好会有，所以要加入if line过滤
                if line:
                    chunk = json.loads(line)
                    if "message" in chunk:
                        # {'role': 'assistant', 'content': '吗'}
                        content = chunk["message"]["content"]
                        if self.clean_markdown:
                            cleaned_content = self._clean_markdown(content)
                            content = cleaned_content
                        if add_history:
                            assistant_content += content
                        if self.stop_event.is_set() or self.stop_event2.is_set():
                            break
                        yield content

            if add_history:
                self.history.append({'role': 'assistant', 'content': assistant_content})
    
    def single_chat(self, user_prompt, system_prompt=''):
        """单轮对话返回生成器，没有任何记忆能力"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})
        return self._stream_response(messages)
    
    def single_chat_print(self, user_prompt, system_prompt='', is_printing=True):
        """单论对话返回一个字符串"""
        generator = self.single_chat(user_prompt, system_prompt)
        all_response = ''
        for chunk in generator:
            if is_printing:
                print(chunk, end="", flush=True)
            all_response += chunk
        if is_printing:
            print()
        return all_response
    
    def chat(self, user_prompt, system_prompt=''):
        """连续对话返回生成器，有记忆能力"""
        if system_prompt:
            # 只保留一个系统提示词
            self.history = [msg for msg in self.history if msg["role"] != "system"]
            self.history.append({"role": "system", "content": system_prompt})
        self.history.append({"role": "user", "content": user_prompt})
        return self._stream_response(self.history, add_history=True)
    
    def chat_print(self, user_prompt, system_prompt='', is_printing=True):
        """连续对话返回一个字符串"""
        generator = self.chat(user_prompt, system_prompt)
        all_response = ''
        for chunk in generator:
            if is_printing:
                print(chunk, end="", flush=True)
            all_response += chunk
        if is_printing:
            print()
        return all_response


if __name__ == "__main__":
    client = OllamaClient(
        model="qwen3:30b-a3b-instruct-2507-q8_0",
        temperature=0.55,
        num_ctx=45000,
        )
    client.chat_print("你好")
    client.chat_print("给我写一篇科幻小说吧")
    for _ in client.history:
        print(_)
    """
    .history 列表格式，用于伪造对话记录
    {'role': 'user', 'content': '你好'}
    {'role': 'assistant', 'content': '你好！有什么我可以帮你的吗？😊'}
    {'role': 'user', 'content': '你是谁？'}
    {'role': 'assistant', 'content': '你好呀！我是Qwen，是阿里云研发的超大规模语言模型。你可以叫我通义千问，也可以叫我Qwen～我是一个热爱学习、乐于助人的AI朋友，可以陪你聊天、帮你写故事、写公文、写邮件、写剧本，还能编程、回答问题、提供各种信息和建议。有什么我可以帮你的吗？✨'}
    """
