
import sounddevice as sd
import numpy as np

# --- 配置参数 ---
SAMPLE_RATE = 44100  # 采样率
BLOCK_SIZE = 4096    # 每次回调处理的样本数 (缓冲区大小)
AMPLITUDE = 0.5      # 振幅 (0.0 到 1.0，注意保护听力)

# --- 全局状态变量 ---
current_freq = 4000.0       # 初始频率
current_phase = 0.0        # 初始相位 (关键：确保连续性)

def audio_callback(outdata, frames, time_info, status):
    """
    这是声卡的回调函数。
    当声卡需要播放数据时，会自动调用此函数。
    """
    global current_phase, current_freq

    if status:
        print(status)

    # 生成时间轴 t (0, 1/SR, 2/SR ... 对应当前块的frames长度)
    t = np.arange(frames) / SAMPLE_RATE
    
    # 计算当前块的角度增量
    # 公式：相位 = 旧相位 + (2 * pi * f * t)
    # 使用广播机制快速计算整块数据
    angles = 2 * np.pi * current_freq * t + current_phase
    
    # 生成正弦波数据
    # 注意：sounddevice 需要 float32 格式
    wave = AMPLITUDE * np.sin(angles)
    
    # 将数据转换为 float32 并填入输出缓冲区
    # outdata 是一个二维数组 [frames, channels]，这里用 reshape 匹配
    outdata[:] = wave.reshape(-1, 1).astype(np.float32)
    
    # --- 关键步骤：更新全局相位 ---
    # 计算这块数据结束时的相位，留给下一块使用
    # 取模 2*pi 防止数值过大溢出
    current_phase = (angles[-1]) % (2 * np.pi)

def listen_for_commands():
    """
    监听键盘输入，用于实时修改频率
    """
    global current_freq
    print("\n--- 正弦波振荡器已启动 ---")
    print(f"当前频率: {current_freq} Hz")
    print("输入新的频率值并回车来改变频率 (例如: 1000)")
    print("输入 'q' 或 'quit' 退出\n")
    
    while True:
        try:
            # 获取用户输入
            user_input = input("> ")
            
            if user_input.lower() in ['q', 'quit']:
                print("停止播放...")
                sd.stop()
                break
            
            new_freq = float(user_input)
            if new_freq > 0:
                current_freq = new_freq
                print(f"频率已更新为: {current_freq} Hz")
            else:
                print("频率必须大于0")
                
        except ValueError:
            print("请输入有效的数字")

if __name__ == "__main__":
    try:
        # 创建音频流
        stream = sd.OutputStream(
            channels=1,                # 单声道
            samplerate=SAMPLE_RATE,    # 采样率
            blocksize=BLOCK_SIZE,      # 块大小
            callback=audio_callback,   # 核心回调函数
            dtype=np.float32
        )
        
        with stream:
            listen_for_commands()
            
    except Exception as e:
        print(f"发生错误: {e}")
