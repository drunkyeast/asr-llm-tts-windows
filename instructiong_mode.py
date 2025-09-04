import open_softwares
import time


class InstructionMode:
    """传入实例,这个模式的回答就不要流式传输了"""
    def __init__(self, llm_client, input_text, system_prompt='', assistant_name=''):
        """若改变指令映射,需要配置方法，需要修改系统提示词"""
        self.command_mapping = {
            '无法识别您的指令': self.instruction_error,
            # 分割
            '为您打开微信': self.open_wechat,
            '为您关闭微信': self.close_wechat,
        }

        self.assistant_name = assistant_name
        self.llm_client = llm_client
        self.input_text = input_text
        if not system_prompt:
            with open('asset/prompt/insturction_prompt.txt', 'r', encoding='utf-8') as f:
                system_prompt = f.read()
        self.system_prompt = system_prompt
        self.check_command_loop = 3

    def _check_command(self, answer):
        """防止大模型不按要求回复"""
        if answer in self.command_mapping:
            self.check_command_loop = 3
            return answer
        elif self.check_command_loop > 0:
            instruction = "Error: 请按照 <system> 格式要求回复"
            print(f"系统自动回复：{instruction}, 倒数 {self.check_command_loop} 次")
            print(f"{self.assistant_name}：", end='')
            new_answer = self.llm_client.chat_print(instruction)
            self.check_command_loop -= 1
            # 递归一下，大模型抽风了就管不了了
            return self._check_command(new_answer)
        else:
            self.check_command_loop = 3
            return '指令无法识别'

    def run(self):
        # answer 是个字符串
        print(f"{self.assistant_name}：", end='')
        answer = self.llm_client.chat_print(self.input_text,system_prompt=self.system_prompt)
        answer = self._check_command(answer)
        return self.command_mapping[answer]()

    """
    指令映射方法
    """
    def instruction_error(self):
        print('指令无法识别')
        return False

    def open_wechat(self):
        open_softwares.open_application(r'C:\Program Files\Tencent\Weixin\Weixin.exe')
        return True
    def close_wechat(self):
        open_softwares.close_application('Weixin.exe')
        return True
    
if __name__ == "__main__":
    from ollama_client import OllamaClinet
    llm_client = OllamaClinet()
    input_text = "为我打开微信"
    instruction_mode = InstructionMode(llm_client, input_text, assistant_name='小智')
    instruction_mode.run()
    time.sleep(2)
    input_text = "为我关闭微信"
    instruction_mode.input_text = input_text
    instruction_mode.run()