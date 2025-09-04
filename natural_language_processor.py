from ollama_client import OllamaClinet
from instructiong_mode import InstructionMode


class NaturalLanguageProcessing:
    def __init__(
            self,
            assistant_name='小智',
            # 可扩展，更换 openai 需要手写一个客户端，使用格式需要与 OllamaClient 相同
            llm_client=OllamaClinet
            ):
        self.assistant_name = assistant_name
        # 实例化 llm_client
        self.llm_client = llm_client(clean_markdown=True)

    def _merger(self, response, is_printing=False):
        # 合并token长度
        tokens = 0
        # 分为两级合并, 短一点比较适合 CosyVoice 输出语音
        tokens_1 = 8
        tokens_2 = 14
        chunks = ''
        for chunk in response:
            if is_printing:
                print(chunk, end="", flush=True)
            tokens += 1
            chunks += chunk
            if tokens >= tokens_2 and chunk and chunk[-1] in {' ', '：', ':', '、', '”', '）', ')'}:
                yield(chunks)
                chunks = ''
                tokens = 0
            elif tokens >= tokens_1 and chunk and chunk[-1] in {'\n', ';', '。', '；', ',', '，', '！', '!', '?', '？'}:
                yield(chunks)
                chunks = ''
                tokens = 0
        if is_printing:
            print()

    def _choice_mode(self, input_text):
        if input_text.startswith("你好小智"):
            # 进入指令模式
            instruction_mode = InstructionMode(self.llm_client, input_text, assistant_name=self.assistant_name)
            return instruction_mode.run()
        else:
            # 聊天模式
            print(f"{self.assistant_name}：", end='')
            response = self.llm_client.chat(input_text)
            response_merged = self._merger(response, is_printing=True)
            for chunk in response_merged:
                print("---")

    def print_something(self):
        self._choice_mode("你好小智，为什么彩虹有七种颜色？")


if __name__ == "__main__":
    chat = NaturalLanguageProcessing()
    chat.print_something()