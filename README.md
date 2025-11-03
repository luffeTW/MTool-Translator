# 日文游戏文本翻译工具

这是一个用于翻译日文游戏文本的自动化工具集，支持使用本地GGUF模型或Ollama进行翻译。

## 功能特点

- 🎮 自动过滤非游戏文本，只保留日文和汉字内容
- 🤖 支持两种翻译方式：
  - 使用Ollama API（推荐，支持GPU加速）
  - 直接使用GGUF模型文件
- 💾 自动保存翻译进度，支持断点续传
- 📊 实时显示翻译进度条
- 🎯 针对Sakura模型优化，专门用于日文轻小说翻译

## 项目结构

```
.
├── data/                           # 数据目录
│   ├── 1.ManualTransFile.json     # 原始翻译文件
│   ├── 2.Filterd.json             # 过滤后的文件
│   └── 3.translated.json          # 翻译结果
├── model/                          # 模型文件目录（放置GGUF模型）
├── filter_game_text.py            # 文本过滤脚本
├── translate_with_ollama.py       # 使用Ollama翻译（推荐）
├── translate_with_gguf.py         # 使用GGUF文件翻译
└── README.md                       # 本文件
```

## 安装依赖

### 1. 创建虚拟环境（推荐）

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

### 2. 安装Python包

```bash
pip install tqdm requests
```

### 3. 安装Ollama（推荐方式）

从 [Ollama官网](https://ollama.ai/) 下载并安装。

然后拉取Sakura模型：

```bash
ollama pull hf.co/SakuraLLM/Sakura-14B-Qwen2.5-v1.0-GGUF
```

## 使用方法

### 步骤1: 过滤文本

将原始JSON文件放入 `data/1.ManualTransFile.json`，然后运行：

```bash
python filter_game_text.py
```

这将生成 `data/2.Filterd.json`，只包含日文和汉字的游戏文本。

### 步骤2: 翻译文本

#### 方式A: 使用Ollama（推荐）

1. 启动Ollama服务（如果未自动启动）：

```bash
ollama serve
```

2. 运行翻译脚本：

```bash
python translate_with_ollama.py
```

#### 方式B: 使用GGUF文件

1. 将GGUF模型文件放入 `model/` 目录
2. 安装依赖：

```bash
pip install ctransformers
```

3. 运行翻译脚本：

```bash
python translate_with_gguf.py
```

## 配置选项

### translate_with_ollama.py

在脚本底部可以修改以下参数：

```python
input_file = "data/2.Filterd.json"          # 输入文件
output_file = "data/3.translated.json"      # 输出文件
model = "hf.co/SakuraLLM/Sakura-14B-Qwen2.5-v1.0-GGUF:latest"  # 模型名称
start_from = 0                               # 从第几条开始（断点续传）
save_interval = 50                           # 每翻译多少条保存一次
```

### filter_game_text.py

可以修改过滤规则，在 `is_non_game_text()` 函数中添加或移除模式。

## 翻译格式

输入/输出JSON格式：

```json
{
    "原文(日文)1": "翻文(中文)1",
    "原文(日文)2": "翻文(中文)2"
}
```

## 性能说明

- 使用RTX 4080 SUPER GPU，翻译速度约为每条2-3秒
- 54,259条记录预计需要30-45小时完成
- 建议在空闲时间运行，可以随时中断和继续

## 注意事项

1. **模型文件**: GGUF模型文件通常很大（数GB），建议放在本地，不要提交到Git
2. **数据文件**: 翻译数据可能包含版权内容，请谨慎分享
3. **断点续传**: 脚本会自动保存进度，意外中断后可以继续翻译
4. **GPU使用**: Ollama会自动检测并使用可用的GPU

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
