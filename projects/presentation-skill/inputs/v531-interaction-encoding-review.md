# `deck-architect` v5.3.1 第一性原理補完筆記（與 v5.3 互補合流 · 去敏封存）

> **定位說明**：
> - 前一版 **v5.3（`ff30494`，原則 #51–#53，見 `inputs/v52-multi-run-first-principles-review.md`）** 已落地：頁面角色分級與鎖序分流、增量偵察防雷（`pre-flight-batchN.md` 與異常只報警）、抽象海拔鎖與兩層語氣分離、既有親筆摘要優先權、零元文字律與圖文同格同尺度綁定、1920 遠距大舞台比例、`chapters[].tabs: false` 原生隱藏 `#tabs`、Round 0 可轉 PPTX 設計傾向旗標。
> - 本輪 **v5.3.1（原則 #54–#55）** 從實測 #1／#2／#3 交叉信號補齊 v5.3 尚未涵蓋的四項正交、零過擬合互補缺口，並以**實測 #2 正要進入的 Gate 2a → Gate 3（核心互動頁比稿與全場展開）作為獨立 Hold-out 驗證集**。

---

## 一、v5.3.1 四項互補精煉（全部遵守零新關卡、零美感硬錯、條件觸發）

| 項次 | 補完缺口（v5.3 未覆蓋） | 落地檔案 | 防 Overfitting 邊界 |
|---|---|---|---|
| **1. Gate 1b `≤10` 行 ASCII 視覺線框 × 條件式 3 行 `slide_plan.interaction` 契約** | 核心頁僅有 3 行文字骨架，仍易在 Gate 2a 被錯畫成多欄文字牆；含頁內點擊切換／篩選的互動頁缺乏預設焦點、可點 vs 靜態列邊界、同類細項合併規則，易在交付後反覆修點擊邏輯 | `references/grill.md`、`templates/storyboard.yaml`、`scripts/lint.py`、`SKILL.md` | 靜態頁 **100% 省略 `interaction`**（0 警告、0 負擔）；`lint.py` 僅在填寫時驗證為合法 mapping |
| **2. 自明視覺編碼三律補完（刻度等比＋色點內嵌）× 視距字級軟階梯** | 除零元文字與同格同尺度外，補齊「**刻度等比真實**（柱長／弧長不人為拉伸）」與「**狀態色點直接嵌進既有統計文字**」；並把遠距高階會議室（`talk`/`discuss`）vs 桌面自讀（`read`/`scaffold`）整理成兩列軟參考階梯 | `references/visual-guidance.md`、`references/contexts.md`、`SKILL.md` | 純 Builder 先驗規格＋單輪 Critic 目視複核，絕不在 `check.mjs` 寫死硬性字級報錯 |
| **3. `0-step` 全頁閱讀拍序契約（Reading-Order Choreography）** | 單一原語慢板不等於整頁拍序正確；`0-step` 自由畫布容易同秒齊發或以 `200ms` 過渡搶跑 | `references/motion-system.md`、`references/visual-guidance.md`、`SKILL.md` | 規定依 `zones 1→2→3` 切 3–4 個大拍（`≥350–500ms`），`?still=1`/`B`/PDF 維持瞬切終態 |
| **4. 零腦補推論護欄 × 兩項條件協議（色稿雙軌取色／定期更新單一 JSON）** | 空白格、未定義符號（如 `★`／色標）或跨檔同名易被過度推論為負面狀態；提供色稿參考圖或定期每週更新母版時缺標準化承接協議 | `templates/pre-flight.md`、`references/grill.md`、`references/contexts.md`、`SKILL.md` | 色稿雙軌取色僅於上傳色稿／母簡報時觸發；單一頂層 JSON（含可選 `%` 自動重算）僅於 `製作節奏 = 定期更新` 觸發 |

---

## 二、驗證策略：Hold-out 獨立驗證

- **發現／訓練集**：實測 #1（15 頁跨單位例會＋原生 PPTX）與實測 #3（6 頁每週更新高階行動總覽）＋早先多附件標準壓測。
- **獨立驗證集（Hold-out）**：實測 #2（11 頁年度成果匯報）已簽核 Gate 1b、正要啟動 Gate 2a 核心互動頁三風格比稿；可直接實測 v5.3.1 的 **ASCII 線框＋3 行互動契約＋自明三律＋視距軟階梯＋`0-step` 閱讀拍序** 能否一次畫中互動頁且不誤傷非互動靜態頁。
