# Dragon Link (灵龙链路)

M5StickC Plus2 上的赛博图腾——一只像素小龙挂件，通过 WiFi 与 Mac 实时联动。

核心功能：**无线语音输入法** + **桌面像素龙宠物**

## 功能

- **无线语音输入** — 点击 A 键开始录音，再点停止，语音自动识别并输入到 Mac 当前焦点窗口
- **一键发送** — 点击 B 键模拟回车键，直接发送
- **像素龙宠物** — 可爱 Q 版像素龙，状态由电量 + 使用频率驱动
- **桌面联动** — Mac 屏幕右下角同步显示像素龙 (PySide6)
- **录音计时器** — 屏幕显示录音进度条和倒计时
- **30 秒录音** — 最长支持 30 秒连续录音

## 架构

```
M5StickC Plus2 ←── WebSocket (WiFi) ──→ Mac Python Server
     │                                       │
  像素小龙                              桌面精灵 (PySide6)
  语音录入 (16kHz)                      STT (faster-whisper)
  电量/活力条                           pynput 模拟键盘输入
```

## 快速开始

### 服务端 (Mac)

```bash
cd ~/project/dragon-link
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m server.main
```

### 固件 (M5StickC Plus2)

1. 设备刷入 UIFlow2.0 固件 (8MB)
2. 复制 `firmware/config.example.py` 为 `firmware/config.py`，填写 WiFi 和服务器 IP
3. 上传固件：

```bash
pip install mpremote
mpremote connect /dev/cu.usbserial-* fs cp firmware/*.py :
mpremote connect /dev/cu.usbserial-* reset
```

### 其他电脑

```bash
curl -sL https://raw.githubusercontent.com/Willowvvvvv/dragon-link/main/setup.sh | bash
```

## 操作方式

| 操作 | 说明 |
|---|---|
| **点击 A 键** | 开始/停止录音（切换模式，不用按住） |
| **点击 B 键** | 发送（模拟回车键） |
| **充电** | 小龙进食动画，活力恢复 |

## 项目结构

```
firmware/           M5StickC Plus2 MicroPython 固件
  main.py           主循环 (录音/按键/WS通信)
  sprites.py        Q版像素龙精灵数据
  dragon_renderer.py 屏幕渲染 (龙/活力条/录音计时器)
  voice_recorder.py  录音 (16kHz/30秒/PCM)
  ws_client.py       WebSocket 客户端 (零掩码优化)
  config.example.py  配置模板
server/             Mac 端 Python 后端
  main.py           入口 (WS服务/桌面宠物)
  ws_hub.py         WebSocket 消息处理
  audio_pipeline.py STT (faster-whisper-small)
  desktop_pet/      PySide6 桌面精灵
```

## 技术亮点

- **零掩码 WebSocket** — 跳过 MicroPython 逐字节 XOR 循环，发送速度质变
- **二进制 PCM 传输** — 省掉 base64 编码，数据量减 33%
- **16kHz 采样** — Whisper 原生训练频率，中文识别更准
- **VAD 过滤** — 自动过滤静音段，减少幻觉

## License

MIT
