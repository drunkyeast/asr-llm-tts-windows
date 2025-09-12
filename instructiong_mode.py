from open_softwares import OpenSoftwares
from ollama_client import OllamaClinet

import time
import json
from queue import Queue
from threading import Thread
from threading import Event

class InstructionMode:
    """传入实例,这个模式的回答就不要流式传输了"""
    def __init__(
            self, 
            tts_text_queue: Queue,
            playmusic_filename_queue: Queue,
            playeffect_filename_queue: Queue,
            
            llm_client, 
            input_text='', 
            system_prompt='', 
            assistant_name='小智'):
        """1. 若改变指令映射, 2. 需要配置方法，3. 需要修改系统提示词"""
        self.command_mapping = {
            '无法识别您的指令': self.instruction_error,
            # 1️⃣ (1 / 3) 变更指令的地方
            '为您打开微信': self.open_wechat,
            '为您关闭微信': self.close_wechat,
        }

        self.control = OpenSoftwares()
        self.assistant_name = assistant_name
        self.llm_client = llm_client
        self.input_text = input_text
        if not system_prompt:
            with open('assets/prompts/insturction_prompt.txt', 'r', encoding='utf-8') as f:
                system_prompt = f.read()
        self.system_prompt = system_prompt
        self.check_command_loop = 3
        self.check_json_loop = 3

        self.tts_text_queue = tts_text_queue
        self.playmusic_filename_queue = playmusic_filename_queue
        self.playeffect_filename_queue = playeffect_filename_queue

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
        
    def _is_valid_json(self, json_str):
        try:
            json.loads(json_str)
            return True
        except ValueError:
            return False
        except TypeError:
            return False

            

    def run(self):
        # answer 是个字符串
        print(f"{self.assistant_name}：", end='')
        answer = self.llm_client.chat_print(self.input_text,system_prompt=self.system_prompt)
        answer = self._check_command(answer)
        return self.command_mapping[answer]()


    """
    👇 指令映射方法
    """
    def instruction_error(self):
        print('指令无法识别')
        return False
    # 2️⃣ (2 / 3) 配置指令方法的地方
    def open_wechat(self):
        self.control.open_application(r'C:\Program Files\Tencent\Weixin\Weixin.exe')
        self.tts_text_queue.put('为您打开微信')
        return True
    def close_wechat(self):
        self.control.close_application('Weixin.exe')
        self.tts_text_queue.put('为您关闭微信')
        return True
    
    """
    👇 尚未写入提示词或者指令映射的方法, 删了也不影响啥，适合独立使用
    """
    def _check_json(self, answer):
        if self._is_valid_json(answer):
            self.check_json_loop = 3
            return answer
        elif self.check_json_loop > 0:
            instruction = "Error: 请严格按照 `json` 格式回复，请检查格式。以 `{` 开头， `}` 结尾"
            print(f"系统自动回复：{instruction}, 倒数 {self.check_json_loop} 次")
            print(f"{self.assistant_name}：", end='')
            new_answer = self.llm_client.chat_print(instruction)
            self.check_json_loop -= 1
            # 依旧是递归
            return self._check_json(new_answer)
        else:
            self.check_json_loop = 3
            return "指令无法识别"
        
    def json_instruction(self):
        self.llm_client.history = []
        with open('assets/prompts/insturction_prompt_json.txt', 'r', encoding='utf-8') as f:
            system_prompt = f.read()
        # 故意误导
        input_text = "把空调调高10度,以 ```json 开头"
        answer = self.llm_client.chat_print(input_text, system_prompt=system_prompt)
        answer = self._check_json(answer)



if __name__ == "__main__":

    llm_client = OllamaClinet()
    input_text = "为我打开微信"
    instruction_mode = InstructionMode(llm_client, input_text, assistant_name='小智')
    instruction_mode.run()
    time.sleep(2)
    input_text = "为我关闭微信"
    instruction_mode.input_text = input_text
    instruction_mode.run()
    print(llm_client.history)
    
    # instruction_mode = InstructionMode()
    # instruction_mode.json_instruction()