---
name: deck-architect
description: 兩大主柱驅動的簡報架構與互動舞台技能（v5.6.1），成品是投影片或往下捲的網頁：【主柱 1｜架構與內容】偵察子代理分批隔離附件（防雷零腦補＋選用色稿雙軌取色）、零重讀收碎片，依頁面角色與抽象海拔破框架構，契約子代理產出 slide_plan、ASCII 線框與條件式互動契約；【主柱 2｜排版與呈現】關鍵實作頁活體比稿與自明單層活範本，依視距階梯與閱讀拍序，100% 派乾淨 Builder 與單輪 Critic 交付從容慢板互動 HTML 與 PDF。凡規劃、製作或改寫任何簡報、投影片、PPT、deck、提案、報告、演講、發表會、年度成果、週報、教學課程、作品集或產品介紹網頁皆適用。Use for any presentation, slides, pitch deck or talk.
---

# Deck Architect v5.6.1：兩大主柱 × 透明五關 × 全程零膨脹子代理舞台

## 兩大核心主柱與職責邊界

1. **主柱一｜架構與內容（Gate 1a → Gate 1b）**：先以偵察子代理 100% 分批隔離原始附件雜訊並守住異常防雷與零腦補護欄，主代理輕裝專注多輪顧問對焦（**零刪減對話輪數**），拍板**單軸架構、頁面角色與破框敘事骨架**（1a），校準**抽象海拔、價值翻譯與正式語氣**後，由契約起草子代理寫入去重版 `brief.md`、`storyboard.yaml` 逐頁 `slide_plan`（含**核心頁 `≤10` 行 ASCII 視覺線框**與**條件式 3 行互動契約**）（1b）。
2. **主柱二｜排版與呈現（Gate 2a → Gate 2b → Gate 3）**：以**自明視覺編碼三律（靜態三秒零補丁看懂）× 視距字級階梯 × 從容慢板閱讀拍序**為核心——拿最關鍵的 **1 頁實作內容**並行畫出 **3 套風格活體比稿**（2a），合成定版 `deck.css` 與活範本確認**沒走鐘**（2b），再 **100% 由乾淨上下文 Builder 子代理**精雕全場並經 `check.mjs` ＋ **單輪只讀 Critic** 交付極致 HTML 與 PDF（3）。

---

## 三條最高互動鐵律（全程強制遵守）

1. **⛔ 明確同意才過關**：每完成一個階段，**必須停下來以互動表單（`ask_question`）獲得使用者明確同意**，嚴禁自行跨入下一階段或一次偷跑兩關。
2. **🗺️ 進場先講目的與驗收點**：
   - **Round 0 首輪必附「全程 5 關導覽路線圖」**，讓使用者一眼掌握全局與當前位置；
   - **每次進入新階段的第一句話**，必先清楚標明：**「目前在第 X 關、這一關的目的是什麼、您只需確認哪幾件事」**。
   - 每個推薦選項都必須寫明**扣回本案事實（受眾、場合、素材、限制）的具體理由**，並在關卡表單主動附上**推薦方案最弱的一點／最沒把握的假設**邀請挑戰（防被動同意）。
3. **📋 問題一次問完**：能用文字回答的，第一張表單全部問完，不要一題一輪；**要看了圖才能選的（風格、配色）等有圖再問**。形式和受眾做成複選，寫明可以合併。排法見 `references/grill.md` 第一節第 5 條。

---

## 全流程五道透明關卡（5-Gate State Machine）

```text
Round 0（偵察子代理 100% 分批隔離讀附件＋零腦補防雷 → 亮 5 關路線圖＋收硬限制與心中講法）
  ──同意──▶ ⛔ Gate 1a（多輪顧問深挖、零重讀收碎片 → 拍板架構骨架、頁面角色與 30 秒邏輯鏈）
  ──同意──▶ ⛔ Gate 1b（對焦海拔／語氣／減法 → Scribe 寫去重 brief＋slide_plan＋ASCII 線框／互動契約 → 預選 3 風格）
  ──同意──▶ ⛔ Gate 2a（3 位乾淨 Builder 並行畫最關鍵 1 頁實作活體比稿 ＋ 混搭建議）
  ──同意──▶ ⛔ Gate 2b（合成 deck.css ＋ 定版活範本 1–2 頁，花 1 輪確認自明視覺與閱讀拍序沒走鐘）
  ──同意──▶ ⛔ Gate 3 （全頁 Builder 子代理精雕 ＋ 步進分鏡條 ＋ 單輪 Critic → HTML 與 PDF 收尾）
```

> **快速模式（例行週會／趕時間）**：Round 0 硬限制照問（有附件同樣派偵察子代理隔離）→ 合併為單輪精簡架構與逐頁清單確認（Gate 1b）→ **跳過 Gate 2a/2b 的風格比稿與 Critic**，直接派乾淨 Builder 子代理套用推薦風格；**配色仍用真的第一張內容頁換三組給使用者選**（每期都做的報告沿用上一期，不用再問），再產出 `deck.html` 送 Gate 3。
>
> **小份合併**：內容頁 3 張以內，或只做一份捲動網頁時，1a 和 1b 放同一張表單，2a 和 2b 合成一次看。同意仍然要拿到，只是少填幾次表單。1a、1b 合併時先用白話逐頁清單加一張草圖問，選完才派起草子代理（`references/grill.md` 第一節第 5 條）。
>
> **成品是往下捲的網頁時**：五關照走，讀 `references/scroll-page.md`。不寫 `storyboard.yaml`、不跑 `assemble.py` 與 `check.mjs`；從 `templates/scroll-page.html` 起手，用 `scripts/scroll_check.mjs` 檢查。

---

## 工作目錄結構（預設 `./decks/<name>/`）

```text
decks/<name>/
├── pre-flight.md            # Round 0：偵察官子代理產出之附件摘要（多批補檔另存 pre-flight-batchN.md 防衝突）
├── fragments.md             # Round 0 起：素材碎片簿（一律用 scripts/fragments.py 原子追加／列舉／標星，零重讀膨脹）
├── brief.md                 # Gate 1b：Scribe 子代理產出之去重顧問契約（~14 欄，過 lint.py）
├── storyboard.yaml          # Gate 1b 起：章節（支援 tabs: false）、逐頁 slide_plan（含條件式 interaction）、備註與 constraints
├── samples/                 # Gate 2a：關鍵 1 頁之 3 套風格活體 HTML 比稿；Gate 2b：色票與合成驗證
├── deck.css                 # Gate 2b 定版：字體聲音、雙極 OKLCH 配色與全風格從容慢板參數
├── slides/                  # Gate 2b 活範本 ＋ Gate 3 乾淨 Builder 子代理撰寫之逐頁 HTML 片段
├── deck.html                # Gate 3：assemble.py 三層按需組裝之 100% 離線單檔互動成品
├── deck.pdf                 # Gate 3：check.mjs --pdf 產出之 1920×1080 列印級靜態 PDF
└── check/                   # check.mjs 逐頁截圖、像素 WCAG、步進分鏡條 filmstrip-sXX.jpg 與品管報告
```

---

## 各階段執行規範（主代理全程輕裝：不讀原始附件、不重讀碎片簿、不手寫 YAML/HTML）

### Round 0 ＆ Gate 1a｜架構與敘事骨架腦力激盪（對話輪數零刪減）　⛔ 關卡 1a
主代理僅載入 `references/grill.md`、`references/contexts.md` 與 `references/structure.md`（嚴禁預載主柱二視覺／模組檔）：
1. **Round 0「100% 原始附件絕對隔離 ＋ 增量防雷 ＋ 零腦補護欄」＋ 亮出 5 關路線圖**：
   - **鐵律**：只要使用者提供任何既有檔案、附件或遠端專案（**無論大小格式**，含中途分批補檔），**主代理嚴禁直接讀取任何原始附件**！一律派 **1 位乾淨只讀「偵察官子代理」**依 `templates/pre-flight.md` 產出 `pre-flight.md`（多批補檔寫入獨立 `pre-flight-batchN.md` 並查 SHA-256 防重複）、抄錄使用者原親筆摘要、以 `fragments.py add` 收碎片，**僅回傳第 1–3 節客觀事實與異常防雷摘要（≤ 600 tokens）**（資料異常只報警不擅改；空白格、未定義符號或跨檔同名**零腦補**交使用者定名；舊稿診斷留待使用者說完講法後才動用）。**條件協議**：僅使用者上傳色稿截圖或既有母簡報要求對齊色系時，偵察官於第 5 節加產「裝飾原色＋OKLCH 同色相 `≥4.7:1` 文字色」雙軌表。
   - 亮出 5 關路線圖，用表單一次問齊 **① 既有檔案／起手狀態、② 使用者心中的講法（發散題不標推薦）、③ 架構硬限制複選題（誰上台／誰能改結構／頁數含不含封面目錄／指定模板／會後寄送／後續是否需轉可編輯 PPTX）、④ 標準或快速模式、⑤ 成品形式（投影片／往下捲的網頁，可複選）、⑥ 給誰看（可複選）、⑦ 真的數字與畫面能不能放**。
   - **主題是產品、工具或作品時，先確認「最大的特色是什麼」**：偵察時不要只看一個程式庫，使用者自己在用的版本與排好的自動工作也要看；找到的列成選項請使用者挑。Gate 1b 送出前回頭查：第一個畫面和至少一頁內容講的是它嗎。
2. **零重讀收碎片 ＋ 頁面角色分級 ＋ 破框候選深挖（Design It Twice）**：
   - 每輪收到使用者原話，主代理只呼叫原子追加指令（終端僅回 1 行確認）：
     ```bash
     python3 <skill>/scripts/fragments.py add decks/<name>/fragments.md "原話想法 1" "原話想法 2"
     ```
   - 挑重點碎片 ⭐ 前執行一次 `fragments.py list`，拍板後執行 `fragments.py star`。
   - 釐清雙重目標、主／次受眾與 Grounding、**頁面角色分級（`[實作]`／`[留框待填]`／`[對稱轉場]`／`[他組接手]`）**、標竿盲點、`stage_mode` 與 `Out of Scope`；提出 **3 個本質不同敘事候選**（候選 A 為使用者原構想補強版、候選 C 為破框版；**若章序已由主管鎖定，則收斂為開場定位與包裝比較**），附同一把尺比較、30 秒口述邏輯鏈、逐章頁數配額與最弱假設，停在 **⛔ Gate 1a** 等使用者拍板。

### Gate 1b｜多輪海拔・語氣・減法對焦 ＋ 契約起草子代理產出 `slide_plan` 與線框 ＋ 預確認 3 風格　⛔ 關卡 1b
1. **主代理專注內容硬化、海拔與語氣校準（不減對話輪數）**：
   - 若深挖細節發現某章證據懸空、反方質疑需前置或頁數失衡，**立即回退微調 Gate 1a 骨架**。
   - 校準每頁**抽象海拔**（治理佈局／組織價值／專案進度／技術細節，強制將「技術手段完成」翻譯為「對本單位與跨單位實質價值」）與**上台正式語氣尺度**（與幕後銳利推演分離）；使用者原稿已有親筆摘要時預設忠實承接；與使用者拍板異常數據／未定義符號處置、反方拆彈與減法清單（歸 `notes`/`appendix`）。
2. **派「契約起草子代理（Contract Scribe Subagent）」分流寫檔與 Lint**：
   - 主代理**不親自載入範本與寫長篇 YAML**；將已拍板決策包交給 **1 位乾淨上下文 Contract Scribe 子代理**，由子代理讀取 `pre-flight*.md`、`fragments.md`、`references/content-shapes.md`、`references/presentation-rules.md` 與 `templates/{brief.md,storyboard.yaml}`，撰寫去重版 `brief.md`（~14 欄）與 `storyboard.yaml` 逐頁 `slide_plan`（`job` 7 類、可選 `readiness` 與 `altitude`、`reveal`、`zones ≤ 4`、`visual_encoding`、`anchors` 通過講者試唸與零補丁自明律；**條件式 3 行 `interaction` 契約**：僅頁內含點擊切換／篩選頁填 `default_focus`／`clickable_vs_static`／`group_merge`，靜態頁省略；`signature: true` 優先標於實作頁），並執行：
     ```bash
     python3 <skill>/scripts/lint.py decks/<name>/brief.md
     python3 <skill>/scripts/lint.py decks/<name>/storyboard.yaml --outline
     ```
   - 子代理修完所有 ERROR 後，**僅將 `--outline` 逐頁清單表、核心實作頁 `≤10` 行 ASCII 視覺線框草圖（明寫每區空間比例與視覺載體如圓環／月曆／漏斗／留框，互動頁附 3 行互動契約）與軟提醒摘要（~600 tokens）回傳主代理**。
3. **⛔ Gate 1b 表單簽核（含最後一題文字預確認 3 個風格方向）**：
   - 簽核內容減法、海拔／異常口徑、逐頁規劃（含留框頁範圍、核心頁 `≤10` 行 ASCII 視覺線框與條件式互動契約）及最沒把握的一頁；
   - **最後一題**依 `contexts.md`〈主題類型總表〉推薦，確認拿 **`signature` 關鍵實作頁**並行試畫哪 **3 款風格**（附理由，提示可選看 `assets/style-library.html`），同意後進 Gate 2a。

### Gate 2a｜同題實作內容 3 風格並行活體比稿　⛔ 關卡 2a
主代理讀 `references/samples.md`（各風格 `styles/<id>.md` 由子代理各自讀取）：
1. **並行派 3 位乾淨上下文 Builder 子代理**（若 Gate 1b 已指定 1–2 款則依指定數量）：各自只讀 `styles/common.md`（所有風格共用的規則）、負責的 1 款風格憲法（嚴守單層容器與自明視覺編碼三律）、`styles/color-system.md`、`visual-guidance.md`（含視距字級階梯）、`motion-system.md`（含 `0-step` 閱讀拍序）與該關鍵頁 `slide_plan`＋`fragments.md`，各產出可試播從容慢板動效的單頁活體 HTML（`samples/opt-{a,b,c}/deck.html`）並過 `check.mjs --jpg --motion`。
2. 派 **1 位只讀 Critic 子代理**掃描截圖與分鏡條，優先複核自明三律（零補丁自明、同格同尺度、刻度等比）、視距階梯、`0-step` 拍序與單層抗疲勞（最多自修 1 輪）。
3. **⛔ Gate 2a 表單拍板**：展示活體樣張（遠端一律直開各目標 `deck.html`，禁巢狀 `<iframe>`），每套附 **「內容結合亮點」與「跨風格混搭建議」**，請使用者選擇單一風格或混搭、明暗極性與 3 組驗證過的 OKLCH 配色（`oklch.py --palette`；若有色稿雙軌採樣則優先對齊）。**配色一律用真的頁面換色截圖給使用者看**（投影片用比稿那一頁，捲動網頁用第一個畫面），不要只給色塊或文字；選完它就是成品的一頁。

### Gate 2b｜合成 `deck.css` 與定版活範本「沒走鐘」確認　⛔ 關卡 2b
1. **無論單選或混搭**，派乾淨 Builder 子代理建立最終 `deck.css`、更新 `storyboard.yaml` 呈現設定（同章 >2 頁若採頁內自訂定位條可設 `chapters[].tabs: false`），合成 **定版活範本（`1–2` 張實作頁：`signature` 核心頁 ＋ 另一種異質構圖頁）**，用 `assemble.py --only <頁碼>` 只組這幾頁（見 `references/samples.md`），過 `check.mjs --jpg --motion` ＋ 單輪 Critic。
2. **⛔ Gate 2b 表單確認（必花 1 輪，防混搭、自明編碼、海拔、視距或拍序走鐘）**：確認空間異質、自明三律、單層留白、圖文同格切齊與從容慢板閱讀拍序沒走鐘後，活範本留駐 `slides/` 作為全場標竿。

### Gate 3｜100% 子代理精雕 ＋ 單輪有界 Critic → 極致 HTML 與 PDF 收尾　⛔ 關卡 3
1. **100% Builder 職能隔離（廢除主代理手寫 HTML）**：
   - 哪怕剩餘僅 1 頁，也一律派**乾淨上下文 Builder 子代理**撰寫 `slides/*.html`（剩餘 >4 頁時每 3–4 頁一批並行；嚴守**相鄰頁空間主軸異質律**、**自明編碼三律**、Round 0 若勾選「需轉可編輯 PPTX」則採方正向量與真文字；**條件協議**：僅 `製作節奏 = 定期更新` 時將變動數據抽至單一頂層 JSON 物件並預留可選 `%` 自動重算）。
   - **每位 Builder 子代理必讀 6 項精準輸入**：① `brief.md` ＋ `fragments.md` 原話、② `styles/common.md` ＋ `styles/<selected>.md` ＋ `deck.css`、③ Gate 2b 定版 `slides/` 活範本 HTML、④ `references/visual-guidance.md` ＋ `references/motion-system.md`、⑤ 負責頁 `storyboard.yaml`（含 `slide_plan` 與條件式 `interaction`）、⑥ 對應 `references/recipes/*.md` 或 `references/modules/*.md`。
2. **組裝與純工程機械體檢**：
   ```bash
   python3 <skill>/scripts/lint.py decks/<name>/storyboard.yaml
   python3 <skill>/scripts/assemble.py decks/<name>/storyboard.yaml --write-upgrade-list
   node <skill>/scripts/check.mjs decks/<name>/deck.html --jpg --motion --pdf
   ```
   - `assemble.py` 會把**字型（只留用到的字）和本機的圖**包進 `deck.html`，需要 `pip install fonttools brotli`。字型先找 npm 的 `@fontsource`，再找 Google Fonts；**抓不到會印 `[ERROR]` 並以失敗結束，不會默默換字**，先處理再交付。
   - `check.mjs` 嚴守**物理與工程真壞掉**邊界（像素 WCAG、溢出、`<18px`、JS 錯誤、`#stage > .slide` 非 `absolute`、禁 `<g data-draw>`、全場 `data-step` 實測與 `check/filmstrip-sXX.jpg` 分鏡條）。必須 0 錯誤通過。另有四項全冊客觀檢查：`--pdf` 核對 PDF 頁數等於投影片頁數；同資料夾 `storyboard.yaml` 的 `constraints.forbidden` 全文掃描（含抽屜、隱藏步驟、講者備註、無障礙標籤）；文字互相重疊；`meta.min_font` 可調正文字級下限（預設 `18`，遠距投影設 `24`）。
3. **單輪有界只讀 Critic**：派 **1 位乾淨只讀 Critic 子代理**檢視 `check/slide-*.jpg` ＋ `check/filmstrip-sXX.jpg` ＋ `slide_plan` ＋ `lint.py` 軟提醒（重點把關自明三律、視距階梯大舞台佔比、`0-step` 閱讀拍序與單一導航控鍵；每關最多派 Builder 自修 1 輪即停）。
4. **⛔ Gate 3 交付與乾淨收尾在 HTML**：
   - 交付 `deck.html`、`deck.pdf`、操作快捷鍵（`← →`、`G`、`A`、`L`、`S`、`N`、`B`、`P`）與品管摘要。遠端／雲端沙盒環境下，預覽卡片直開目標 `deck.html`（禁巢狀 `<iframe>`），以支援 `HEAD` 之多執行緒常駐伺服器提供 `Content-Disposition: attachment` 一鍵下載頁（與阻塞式表單分開回合避免中斷）或經授權上傳雲端交付。
   - **PPT 轉換邊界（絕不截死圖充數）**：若使用者需可編輯 `.pptx`，由獨立 Phase E PPTX 轉換技能或專責子代理將定案 `deck.html` 轉為文字與圖塊皆可編輯的原生 `.pptx`（+12% 東亞字寬碰撞檢測、零截圖貼字）。

---

## 九條核心鐵律

1. **透明導覽、同意才推進**：Round 0 亮全圖、進關先講目的與驗收點、未獲表單同意絕不跨關。
2. **單一真相來源與去重契約**：章節（支援 `tabs: false`）、導航、`slide_plan`（含條件式 3 行 `interaction`）與 `notes` 只寫在 `storyboard.yaml` 一處；`brief.md` 只留 ~14 個承重欄位。
3. **總結永遠不當主標題**：主標題只寫路標（≤12 字）且為全頁最大的文字（圖裡的數字可以更大）；核心結論放副標或錨點。
4. **自明視覺錨點、零腦補與對準海拔**：一般卡片 ≤2 層字、符合本頁海拔（技術達成→組織價值）與正式語氣、守零補丁自明（狀態色點嵌既有文字、優先承接使用者既有親筆摘要）；空白格與未定義符號嚴禁腦補；`limitations` 與補充口徑歸 `notes`/`appendix`。
5. **全風格敘事動效「從容慢板」× 閱讀拍序**：描線／生長 `800–1,200ms`、群組交錯 `220–320ms`、因果演變舊態停頓 `0.6s`；`0-step` 自由畫布依閱讀順序切 **3–4 大拍（≥350–500ms）**展開禁同秒齊發；操控互動維持 `~200ms` 跟手、翻頁零鎖死可打斷。
6. **`0-step` 與 `data-step` 正交判準**：`briefing`/`read` 預設 `0-step`；`talk`/`discuss` 凡單頁具 ≥3 個依序推導區塊即啟用 `data-step`（≤5 拍）。
7. **三階字重 × 視距階梯 × 單層容器 × 同格同尺度等比**：遠距會議室放大主標與圖表、桌面自讀守 `≥18px`；卡片內用 `1px` 細線與開放圓點（禁套灰框）；比例條／分段環與文字必置同欄、同排同尺度且刻度等比真實；相鄰頁空間主軸異質；75–20–5 色彩平衡、禁純白純黑底與紫主調（OKLCH H 280–335；產品自己的圖與截圖裡的原色不算，見 `styles/color-system.md`）。
8. **全程 100% 職能與上下文隔離**：主代理不直讀附件（分批 Recon 寫 `pre-flight*.md`、異常只報警零腦補）、不重讀碎片簿（`fragments.py`）、不手寫 YAML（Scribe）、不手寫 HTML（Builder），美感、自明編碼與舞台佔比交單輪只讀 Critic。
9. **100% 確定性靜態終態**：`?still=1`、`B` 鍵與列印 PDF 下所有圖表、數字與多步 `data-step` 皆完整展開且像素 WCAG 達標。

---

## 參考檔按需索引（依角色嚴格分流載入）

| 檔案 | 誰在何時載入 |
|---|---|
| `references/grill.md` | **主代理**（Round 0、Gate 1a、Gate 1b）：顧問追問、零腦補護欄、海拔與角色分級、ASCII 線框與條件式互動契約 |
| `references/contexts.md` | **主代理**（Gate 1a／1b）：判斷 `stage_mode`、視距階梯、定期更新單一 JSON 條件協議與推薦 3 套風格 |
| `references/structure.md` | **主代理**（Gate 1a）：單軸方向、Grounding、破框敘事候選與中途改架構成本判斷 |
| `references/samples.md` | **主代理**（Gate 2a／2b）：關鍵 1 頁 3 風格並行活體比稿調度、混搭建議與定版活範本驗收 |
| `templates/pre-flight.md`、`scripts/fragments.py` | **Recon 子代理 ＆ 主代理 CLI**：分批隔離讀取附件（異常防雷、零腦補與條件色稿雙軌取色）；零重讀原子管理 `fragments.md` |
| `references/content-shapes.md`、`references/presentation-rules.md` | **Scribe ＆ Builder 子代理**（Gate 1b／3）：7 類 `slide_plan.job`、`chapters[].tabs: false`、原則 #26 豁免與在地化 |
| `references/visual-guidance.md`、`references/motion-system.md` | **Builder ＆ Critic 子代理**（Gate 2／3）：自明視覺編碼三律、視距階梯、`0-step` 閱讀拍序、從容慢板與品管清單 |
| `styles/index.json`、`styles/common.md`、`styles/color-system.md`、`styles/<id>.md` | **Builder 子代理**（Gate 2／3）：13 款風格庫（4 款就緒）、所有風格共用的規則、用色與面積配比、各風格的規則。說法不同時：風格檔 ＞ `common.md` ＞ 其他參考檔 |
| `references/modules-catalog.md`、`references/modules/*.md`、`references/recipes/*.md` | **Builder 子代理按需**：僅在該頁需要特定互動／影音模組、風格原語或高工藝參考配方時讀取 |
| `references/scroll-page.md`、`templates/scroll-page.html`、`scripts/scroll_check.mjs` | 成品是往下捲的網頁時：**主代理**（Gate 1b 的頁表）、**Builder 子代理**（Gate 2／3）：頁型、釘住與步驟、帶路換頁、加速、起手模板與檢查 |
| `references/progress-report.md` | 定期多人進度回報與 PPTX 檢核（`check_reports.py`）時 |
| `templates/{fragments.md,questionnaire.md,brief.md,storyboard.yaml,deck.css,image-upgrade.md}` | **Scribe ／ Builder 子代理**建立對應標準產出物時 |
