以下是針對 MTool‑Translator 專案 `README.md` 的建議修改版，重點說明它是用於處理 MTool（位於 [https://mtool.app/?lang=chs](https://mtool.app/?lang=chs) ）支援的「導出待翻譯文本」功能（`ManualTransFile.json`）的用途。你可以將下列內容貼回你的 README，並根據需要再微調。

---

# MTool-Translator

這是一個針對 MTool 導出待翻譯文本（`ManualTransFile.json`）進行處理的輔助工具。
當你從 MTool 中導出遊戲或應用的翻譯檔案（格式為 JSON）後，本專案可幫助你：

* 過濾出需要翻譯的文本項目
* 將過濾後的文本送入翻譯流程（支援兩種方式）
* 保存翻譯結果，並便於將譯文回填至原始格式或後續處理

---

## 為什麼使用這個工具？

MTool 本身提供「導出待翻譯文本」功能（通常為 `ManualTransFile.json`），但可能需要你手動篩選、翻譯、回填。
本工具可自動化篩選與翻譯流程，減少手動錯誤、加快效率。
使用本工具，你只需將 `ManualTransFile.json` 放入指定位置，即可進行下一步。

---

## 功能特點

* 自動過濾：將 `ManualTransFile.json` 中的文本過濾，只保留需翻譯的項目（如日文／漢字文本）
* 支援兩種翻譯模式：

  * 使用 Ollama API（推薦，支援 GPU 加速）
  * 使用本地 GGUF 模型檔案
* 翻譯進度自動保存，支持中斷續傳
* 即時顯示翻譯進度，方便監控
* 專為遊戲／應用文本設計，減少非必要內容干擾

---

## 專案結構

```
.
├── data/                         # 資料目錄
│   ├── 1.ManualTransFile.json    # 從 MTool 導出的原始待翻譯檔案
│   ├── 2.Filterd.json            # 過濾後的文本檔案（僅保留需翻譯項目）
│   └── 3.translated.json         # 翻譯結果檔案
├── model/                        # 若使用本地 GGUF 模型，放置模型檔案於此
├── filter_game_text.py           # 過濾腳本：處理 ManualTransFile.json
├── translate_with_ollama.py      # 使用 Ollama API 的翻譯腳本
├── translate_with_gguf.py        # 使用 GGUF 模型的翻譯腳本
└── README.md                     # 本說明檔
```

---

## 安裝依賴

### 1. 建議先建立虛擬環境（推薦）

```bash
python -m venv .venv  
# Windows:
.venv\Scripts\activate  
# Linux/macOS:
source .venv/bin/activate  
```

### 2. 安裝 Python 套件

```bash
pip install tqdm requests
```

### 3. 如使用 Ollama 模式，請安裝`Ollama`

請參考 [Ollama 官網](https://ollama.ai) 取得安裝資訊，並拉取適用模型檔案。

---

## 使用方法

### 步驟 1：將 MTool 導出的 `ManualTransFile.json` 放入 `data/`

將從 MTool 導出的待翻譯檔案 (通常命名為 `ManualTransFile.json`) 複製到本專案的 `data/` 資料夾下。

### 步驟 2：執行過濾腳本

```bash
python filter_game_text.py
```

此步驟會從 `1.ManualTransFile.json` 產出 `2.Filterd.json`，只保留需要翻譯的文本項目。

### 步驟 3：執行翻譯腳本

#### 方式 A：使用 Ollama（推薦）

1. 若尚未啟動 Ollama 服務，先啟動之：

   ```bash
   ollama serve
   ```
2. 執行翻譯腳本：

   ```bash
   python translate_with_ollama.py
   ```

此腳本會從 `data/2.Filterd.json` 讀取，翻譯後輸出至 `data/3.translated.json`。

#### 方式 B：使用 GGUF 模型檔案

1. 將 GGUF 模型檔案放至 `model/` 資料夾中。
2. 安裝附加依賴：

   ```bash
   pip install ctransformers
   ```
3. 執行翻譯腳本：

   ```bash
   python translate_with_gguf.py
   ```

---

## 配置選項

在 `translate_with_ollama.py` 腳本底部，你可調整下列參數：

```python
input_file = "data/2.Filterd.json"          # 輸入檔案
output_file = "data/3.translated.json"      # 輸出檔案
model = "hf.co/SakuraLLM/Sakura-14B-Qwen2.5-v1.0-GGUF:latest"  # 模型名稱
start_from = 0                               # 從第幾條開始（斷點續傳）
save_interval = 50                           # 每翻譯多少條就保存一次
```

在 `filter_game_text.py` 中，你也可根據需求，在 `is_non_game_text()` 函數中修改過濾規則。

---

## 翻譯檔案格式

輸入／輸出 JSON 格式為：

```json
{
  "原文(日文或漢字)1": "翻譯(中文)1",
  "原文(日文或漢字)2": "翻譯(中文)2"
}
```

即：鍵為原文，值為譯文。

---

## 注意事項

1. 模型檔案（尤其 GGUF）通常很大（數 GB），建議放在本機，不要提交至 Git。
2. 請確認你使用 MTool 所導出的 `ManualTransFile.json` 為合法、授權可翻譯的文本。
3. 若翻譯中途中斷，程序可從 `start_from` 所設位置繼續，避免重頭開始。
4. 若使用 GPU 加速 (特別是 Ollama 模式)，確認硬體環境設定正確。

---

## 授權

本專案採用 MIT License，歡迎自由使用、修改與分發。

