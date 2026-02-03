---
trigger: always_on
---

# AI Agent 工作規則

## ⚠️ 關鍵規則（必須遵守）

### 1. Python 執行環境
**每次執行 Python 腳本前，必須先啟用虛擬環境：**
```bash
source /home/dev/projects/_default/.venv/bin/activate
```
若 `.venv/` 不存在，先建立：`python3 -m venv /home/dev/projects/_default/.venv`

### 2. 腳本參數化（最重要）
建立 fal.ai 腳本時：
1. **必須先用 `mcp0_SearchFal` 查詢該模型的完整 API 參數**
2. **將 API 的所有參數都加入 argparse 命令列選項**
3. **禁止將任何參數寫死在腳本中**

不同模型參數名稱不同，不可假設：
- `num_inference_steps` vs `steps`
- `guidance_scale` vs `cfg_scale`
- `seed` vs `random_seed`
- `image_size` vs `width`/`height`

### 3. 文檔更新
- 每寫出一個 Python 腳本，必須將使用方式寫入根目錄 `AGENTS.md`
- 腳本調整後必須同步更新 `AGENTS.md`

---

## 1. Python 腳本開發規範

### 1.1 檔案位置
- 所有腳本放在 `scripts/` 目錄下

### 1.2 命名格式
- 格式：`{provider}_{operation}.py`
- 範例：`seedream_text2img.py`、`flux_img2img.py`、`kling_text2video.py`
- ❌ 禁止以任務目的命名（如 `generate_beach_girl.py`）

### 1.3 API 金鑰
從 `.env` 讀取 `FAL_KEY`，使用 `python-dotenv`：
```python
from dotenv import load_dotenv
import os
load_dotenv()
fal_key = os.getenv('FAL_KEY')
```

## 3. 產出物管理

### 3.1 任務目錄結構
- 每個任務的所有產出物必須存放在獨立的任務目錄中
- 任務目錄位置：`artifacts/{YYYYMMDD}-{HHMMSS}-{任務名稱}/`
- 時間戳格式：`YYYYMMDD-HHMMSS`（年月日-時分秒）
- 任務名稱：使用英文小寫，以底線分隔（如 `beach_girl_banner`、`product_video`）
- 範例：
  - `artifacts/20260129-100300-beach_banner/`
  - `artifacts/20260129-143022-product_showcase/`

### 3.2 任務目錄內容
- 一個任務可能產出多個檔案，全部放在同一任務目錄下
- 產出物命名格式：`{序號}_{model_name}_{描述}.{ext}`
- 序號從 `01` 開始，依產出順序遞增
- 範例目錄結構：
  ```
  artifacts/20260129-100300-beach_banner/
  ├── 01_seedream_initial.png
  ├── 02_seedream_refined.png
  ├── 03_flux_upscaled.png
  ├── params.json
  └── README.md
  ```

### 3.3 參數記錄
- 每個任務目錄必須包含 `params.json`，記錄該任務的所有生成參數
- `params.json` 結構：
  ```json
  {
    "task_name": "beach_banner",
    "created_at": "2026-01-29T10:03:00+08:00",
    "outputs": [
      {
        "filename": "01_seedream_initial.png",
        "model": "seedream-3.0",
        "prompt": "...",
        "parameters": { ... }
      }
    ]
  }
  ```

### 3.4 任務說明檔
- 每個任務目錄可選擇性包含 `README.md`，記錄：
  - 任務目的和背景
  - 使用的提示詞
  - 迭代過程說明
  - 最終選用的產出物

### 3.5 檔案格式規範
- **圖片產出必須使用 `.png` 格式**
- 影片產出使用 `.mp4` 格式
- 音訊產出使用 `.mp3` 或 `.wav` 格式

## 4. 提示詞管理

### 4.1 提示詞儲存位置
- 所有生成的提示詞必須存到 `prompts/` 目錄下

### 4.2 提示詞檔案格式
- 使用 `.md` 格式儲存提示詞
- 檔案命名格式：`{timestamp}_{主題}.md`
- 範例：`20260124_102830_beach_scene.md`
- 若是反推提示詞，主題應簡短描述圖片內容（如 `beach_girl`、`sunset_landscape`）

### 4.3 提示詞內容結構
- 每個提示詞檔案應包含：
  - 提示詞本身
  - 適用的模型
  - 相關參數建議（如有）
  - 生成日期和用途說明

## 5. 參考圖片管理

### 5.1 參考圖片儲存位置
- 所有參考圖片必須下載後存到 `references/` 目錄下

### 5.2 參考圖片命名格式
- 檔案命名格式：`{timestamp}_{description}.{ext}`
- 範例：`20260124_103200_beach_reference.jpg`
- 保留原始檔案格式（jpg, png, webp 等）

### 5.3 參考圖片使用
- 在腳本中使用參考圖片時，應使用相對路徑指向 `references/` 目錄
- 若參考圖片來自網路，下載後再使用，避免直接使用外部 URL

