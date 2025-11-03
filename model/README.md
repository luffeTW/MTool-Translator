# 模型目录

此目录用于存放GGUF格式的语言模型文件。

## 推荐模型

- **Sakura-14B-Qwen2.5-v1.0** - 专门用于日文轻小说翻译的模型

## 下载方式

### 使用Ollama（推荐）

```bash
ollama pull hf.co/SakuraLLM/Sakura-14B-Qwen2.5-v1.0-GGUF
```

### 手动下载

如果需要手动使用GGUF文件，可以从 [HuggingFace](https://huggingface.co/SakuraLLM/Sakura-14B-Qwen2.5-v1.0-GGUF) 下载模型文件并放入此目录。

## 注意

模型文件通常很大（数GB），已在 `.gitignore` 中被忽略，不会被提交到Git仓库。
