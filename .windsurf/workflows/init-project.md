---
description: 初始化專案目錄結構，建立必要的目錄和 AGENTS.md 檔案
---

# 專案初始化 Workflow

執行此 workflow 來建立專案所需的目錄結構。

## 步驟

// turbo
1. 建立必要的目錄結構：
```bash
mkdir -p scripts artifacts prompts references
```

// turbo
2. 確認目錄已建立：
```bash
ls -la
```

3. 檢查各目錄下是否有 AGENTS.md，若沒有則需要建立：
   - `AGENTS.md`（根目錄）
   - `scripts/AGENTS.md`
   - `artifacts/AGENTS.md`
   - `prompts/AGENTS.md`
   - `references/AGENTS.md`

4. 確認 `.env` 檔案存在且包含 `FAL_KEY`

5. 設定 Python 虛擬環境：
   - 先檢查 Python 是否已安裝：
     ```bash
     python3 --version   # Linux/macOS
     python --version    # Windows
     ```
   - 若 Python 未安裝：
     - **Linux (Debian/Ubuntu)**：
       ```bash
       sudo apt update && sudo apt install -y python3 python3-venv python3-pip
       ```
     - **macOS**：
       ```bash
       brew install python3
       ```
     - **Windows**：從 https://www.python.org/downloads/ 下載安裝，安裝時勾選「Add Python to PATH」
   - 建立虛擬環境（若 `.venv` 不存在）：
     ```bash
     python3 -m venv .venv   # Linux/macOS
     python -m venv .venv    # Windows
     ```
   - 啟用虛擬環境：
     ```bash
     source .venv/bin/activate       # Linux/macOS
     .venv\Scripts\activate          # Windows (cmd)
     .venv\Scripts\Activate.ps1      # Windows (PowerShell)
     ```
   - 安裝基本套件：
     ```bash
     pip install python-dotenv requests
     ```

6. 完成後回報目錄結構
