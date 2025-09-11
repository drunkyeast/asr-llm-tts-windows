import time

def print_precise_time(prefix=""):
    """
    打印带精准时间戳的信息
    :param prefix: 自定义前缀（如“任务开始”“任务结束”）
    """
    # 1. 获取当前时间的“秒数部分”和“小数部分”（小数部分对应毫秒、微秒）
    current_time = time.perf_counter()
    seconds = int(current_time)  # 整数部分：从 epoch 时间开始的秒数
    microseconds = int((current_time - seconds) * 1e6)  # 小数部分转微秒（1秒=1e6微秒）
    
    # 2. 格式化时间：年月日 时分秒.微秒
    time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(seconds))
    precise_time_str = f"{time_str}.{microseconds:06d}"  # 微秒补零到6位，确保格式统一
    
    # 3. 打印（前缀+精准时间）
    print(f"[{precise_time_str}] {prefix}")

if __name__ == "__main__":
    # 测试：模拟程序关键节点
    print_precise_time("程序启动，开始执行任务A")
    # 模拟任务耗时（如你的业务代码）
    time.sleep(0.5)  # 睡眠0.5秒，模拟耗时操作
    print_precise_time("任务A执行完毕，开始执行任务B")
    time.sleep(0.3)
    print_precise_time("任务B执行完毕，程序结束")   