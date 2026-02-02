
import sounddevice as sd
import numpy as np
from numba import jit

# --- 配置参数 ---
SAMPLE_RATE = 48000  # 采样率
BLOCK_SIZE = 1024    # 每次回调处理的样本数 (缓冲区大小)
AMPLITUDE = 0.5      # 振幅 (0.0 到 1.0，注意保护听力)

# --- 全局状态变量 ---
current_freq = 4000.0       # 初始频率
current_phase = 0.0        # 初始相位 (关键：确保连续性)

# 使用Numba加速正弦波生成函数
@jit(nopython=True)
def generate_sine_wave(frames, amplitude, phase, phase_increment):
    wave = np.empty(frames, dtype=np.float32)
    for i in range(frames):
        wave[i] = amplitude * np.sin(phase)
        phase += phase_increment
        if phase >= 2 * np.pi:
            phase -= 2 * np.pi
    return wave, phase

def audio_callback(outdata, frames, time_info, status):
    global current_phase, current_freq

    if status:
        print(status)

    # 计算相位增量
    phase_increment = 2 * np.pi * current_freq / SAMPLE_RATE
    
    # 使用加速函数生成波形
    wave, current_phase = generate_sine_wave(frames, AMPLITUDE, current_phase, phase_increment)
    
    # 将数据填入输出缓冲区
    outdata[:] = wave.reshape(-1, 1)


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
