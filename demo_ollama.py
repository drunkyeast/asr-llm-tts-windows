import requests
import json

class OllamaClinet:
    """每一个实例对应一轮对话"""
    def __init__(
            self, 
            host="localhost", 
            port="11434", 
            model="qwen3:0.6b", 
            think=False, 
            temperature=0.6, 
            num_ctx=4096,
            top_p=0.8,
            top_k=20,
            repeat_penalty=1,
            is_default_options=True):
        self.url = "http://" + host + ":" + port + "/api/chat"
        self.model = model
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
        self.history = []

    def _stream_response(self, message, is_printing=False):
        """流式响应生成器"""
        data = {
            "model": self.model,
            "messages": message,
        "stream": True,
        "think": self.think,
        "options": self.options,
        }
        with requests.post(self.url, json=data, stream=True) as response:
            for line in response.iter_lines():
                # 通常情况下不会有空行，如果网络不好会有，所以要加入if line过滤
                if line:
                    # {"model":"qwen3:0.6b","created_at":"2025-09-03T08:20:06.6863756Z","message":{"role":"assistant","content":"字"},"done":false}{"model":"qwen3:0.6b","created_at":"2025-09-03T08:20:06.7212439Z","message":{"role":"assistant","content":""},"done_reason":"stop","done":true,"total_duration":790302200,"load_duration":95949700,"prompt_eval_count":30,"prompt_eval_duration":6236700,"eval_count":16,"eval_duration":686666200}
                    # print(line.decode('utf-8'))
                    chunk = json.loads(line)
                    if "message" in chunk:
                        # {'role': 'assistant', 'content': '吗'}
                        content = chunk["message"]["content"]
                        yield content
                        if is_printing:
                            print(content, end="", flush=True)
    
    def single_chat(self, user_prompt, system_prompt='', is_printing=False):
        """单轮对话，没有任何记忆能力"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})
        return self._stream_response(messages, is_printing)
    
    def chat(self, user_prompt, system_prompt='', is_printing=False):
        """多轮对话，有记忆能力"""
        if system_prompt:
            self.history.append({"role": "system", "content": system_prompt})
        self.history.append({"role": "user", "content": user_prompt})
        return self._stream_response(self.history, is_printing)
    

if __name__ == "__main__":
    chat = OllamaClinet()
    for chunk in chat.chat("写一篇五百字小说"):
        print(chunk, end="", flush=True)



"""

### 1. Temperature（温度）
- **核心作用**：控制输出的“随机性”和“创造性”，本质是调整模型对预测词的概率分布的“平滑程度”。
- **参数范围**：通常为 `0.0 ~ 2.0`（部分框架支持更高值，但效果可能失控）。
- **效果解读**：
  - **低温（0.0 ~ 0.3）**：模型会优先选择概率最高的词，输出更**确定、保守、严谨**，但可能显得生硬、缺乏变化（适合事实问答、代码生成等需要准确性的场景）。
  - **中温（0.4 ~ 0.7）**：平衡随机性和准确性，输出更**自然、流畅**（适合日常对话、文案创作等大多数场景）。
  - **高温（0.8 ~ 2.0）**：模型会更多选择低概率词，输出更**有创意、发散**，但可能出现逻辑混乱、事实错误（适合小说、诗歌等需要想象力的创作场景）。
- **示例**：  
  输入“写一句关于春天的话”：  
  - 低温（0.1）：“春天来了，万物复苏。”（最常规表达）  
  - 中温（0.6）：“春风拂过，柳枝抽芽，桃花漫山遍野地开了。”（自然且丰富）  
  - 高温（1.5）：“春天踮着脚尖跳过溪流，把蒲公英的梦吹向云朵的口袋。”（创意但抽象）

### 2. Top-P（核采样，又称 Nucleus Sampling）
- **核心作用**：通过“概率累积”筛选候选词，控制输出的**多样性和合理性**，与 Temperature 常搭配使用。
- **参数范围**：`0.0 ~ 1.0`。
- **效果解读**：  
  模型会将所有可能的下一个词按概率从高到低排序，然后累积概率，直到达到 Top-P 设定的值，只从这个“核心候选集”中选词。  
  - **低 Top-P（0.2 ~ 0.5）**：候选集小（只选概率最高的少数词），输出**更集中、更确定**（类似低温效果，但逻辑更稳定）。  
  - **高 Top-P（0.6 ~ 0.95）**：候选集大（包含更多中低概率词），输出**更多样、更灵活**（适合需要丰富表达的场景）。  
  - 注意：Top-P=1.0 表示使用所有可能的词，随机性最大化。

### 3. Max Tokens / Max Length（最大令牌数）
- **核心作用**：限制模型生成文本的**最大长度**（令牌是LLM的基本处理单位，1个令牌≈0.75个英文单词/0.5个中文汉字）。
- **参数范围**：根据模型能力设定（如GPT-3.5支持4096令牌，Llama 3支持8192/70000+令牌）。
- **关键注意**：  
  模型的“输入令牌数 + 输出令牌数”不能超过其**上下文窗口（Context Window）** 限制。例如，若输入已占2000令牌，Max Tokens最多设为2096（针对4096窗口的模型），否则会触发截断或报错。
- **使用场景**：需要控制输出篇幅时（如“生成100字摘要”可设Max Tokens=150）。

### 4. Top-K
- **核心作用**：限制候选词的**绝对数量**，只从概率最高的K个词中选择，是比Top-P更“刚性”的多样性控制方式。
- **参数范围**：`1 ~ 模型词汇表大小`（常用10~100）。
- **效果解读**：  
  - Top-K=1：强制选择概率最高的词（完全确定，等同于Temperature=0.0的极端情况）。  
  - Top-K=50：从概率前50的词中选，兼顾多样性和合理性。  
- **与Top-P的区别**：  
  Top-P是“按概率累积选范围”（动态范围，长句/短句候选集大小不同），Top-K是“按固定数量选范围”（静态范围）。实际使用中常组合使用（如Top-P=0.9 + Top-K=50），避免单一参数的局限性。


## 5. Repetition Penalty（重复惩罚）
- **核心作用**：抑制模型**重复生成相同/相似的内容**（LLM常见问题，如反复说同一句话、堆砌相同词汇）。
- **参数范围**：通常为 `1.0 ~ 2.0`（1.0表示无惩罚）。
- **效果解读**：  
  模型生成一个词后，会降低该词在后续生成中的概率，惩罚值越高，抑制重复的效果越强。  
  - 过高（>1.5）：可能导致语句不流畅、用词生硬（为了不重复而强行换词）。  
  - 适中（1.1 ~ 1.3）：既能减少重复，又不影响自然度（适合长文本生成，如小说、报告）。

| 应用场景       | Temperature | Top-P | Top-K | Repetition Penalty | Max Tokens |
|----------------|-------------|-------|-------|--------------------|------------|
| 事实问答/代码  | 0.1 ~ 0.3   | 0.5 ~ 0.7 | 10 ~ 20 | 1.0 ~ 1.1          | 按需设定（如500） |
| 日常对话/文案  | 0.4 ~ 0.7   | 0.8 ~ 0.9 | 30 ~ 50 | 1.1 ~ 1.2          | 按需设定（如1000）|
| 小说/诗歌创作  | 0.8 ~ 1.5   | 0.9 ~ 0.95 | 50 ~ 100 | 1.2 ~ 1.3          | 1000 ~ 4000 |
| 长文本报告     | 0.3 ~ 0.5   | 0.7 ~ 0.8 | 20 ~ 40 | 1.2 ~ 1.4          | 4000 ~ 8000 |

ollama默认：ollama show qwen3:4b-instruct

"""