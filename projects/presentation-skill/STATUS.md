# 狀態：presentation-skill（deck-architect）

> **最新接手點（2026-12-08｜Phase D：36 個成員全部攤開；三個標籤是材料、創意程度、正式程度；8bit 標竿確認，照標竿一張一張重做中）**：
>
> - **這一段做了什麼**：新對話接手 D。原交接要先重排 12 款定位表；使用者沒有採用第一版，要求重新討論「風格按什麼分最好」。經過多輪表單，分類方式整個重定，並做了三張招牌頁試作。**`styles/index.json`、`assets/style-library.html` 與技能原始碼都還沒動。**
> - **使用者的要求（最重要）**：所有風格都要發揮各自最大的獨特性格，彼此互不干涉、脫穎而出，有濃厚的自己的色彩。現有意象圖大多共用同一套標題、總結、條列的文字層，只換畫法，性格出不來。
> - **目前的分法（2026-12-08 使用者確認「就用這三個」）**：
>   1. **不分類型、不設書架**，所有成員攤開成一面牆。**報告類型整個拿掉**（使用者決定）。
>   2. 每個成員三個標籤：
>      - **內容的材料**：這個成員裝得好的材料，可掛多個（一份簡報通常有多種材料）。清單：數字、流程步驟、架構與組成、時間與時程、人物與團隊、照片與現場、文字與觀點、一句主張。
>      - **創意程度**（中規中矩／帶點創意／創意為主）：這是使用者對「嚴謹」的定義——這個風格融入多少創意元素，還是中規中矩。**不是**「內容經不經得起追問」（模型第一次定義錯了）。名稱待使用者確認。
>      - **正式程度**（輕鬆／一般／正式）：這個風格撐得起多正式的場面。與創意程度是兩回事：正式的場面也可以用創意為主的風格（使用者的例子：正式的遊戲產品發表）。
>   3. **溫暖、古老、熱鬧這類「感覺」不當標籤**，從候選的圖上直接看。
>   4. 做簡報時**依材料、創意、正式挑出三個候選**。計分在 `build.py` 的 `score()`：選的材料每裝得下一種加 2、裝不下一種減 1；創意與正式各自相同加 2、差一級加 1。
>   5. **每個成員的骨架從它原本的媒材長出來**。
>   6. **互不干擾由畫面檢驗**（同內容灰階盲測、換主角）。36 個成員裡有 12 個同在「創意為主、輕鬆」，標籤分不開它們；怎麼處理使用者還沒決定。
>   7. 標籤不知道題材合不合（例如遊戲題材配 8bit 像素），這一層由技能在推薦時另外判斷。
> - **模型提醒過使用者的事**：標籤是模型填的第一版，每做一張招牌頁要回頭校正；36 個不必一次做完招牌頁。
> - **成員共 36 個**：原 27 個加使用者從候選裡挑的 9 個新成員（進度匯報：登山路線圖、桌遊棋盤；成果回顧：報紙頭版、相簿與拍立得牆、博物館展牆；技術說明：地鐵路線圖、終端機畫面、實驗紀錄本、建築剖面圖）。新成員都還沒有圖。
> - **使用者已決定的事**：孔版小誌與年輕潮流維持兩個、把排法做出差別；畫作類五種各自有骨架；工程藍圖與素描併成「拆解製圖」；原本同格的 6 組逐組拉開；**三張試作的方向與動態節奏都對，其餘照這個標準做**；下一批**每個類型先各做一張**；優先為**進度匯報、成果回顧、技術說明**新增成員；這一輪**不派子代理**。
> - **使用者指出、模型更正過的四件事**（接手的人不要再犯）：① 只在舊清單上重貼標籤；② 照現有圖的排法分組；③ 照媒材來源分書架（模型自己好整理，不是使用者找風格的方式）；④ 從現有成員倒推報告類型（「現場場域類」「感受理念類」這種沒人這樣稱呼簡報的名字，是配合資料定類別）。
> - **目前的資料**：`outputs/style-taxonomy/build.py`（`SHELVES` 是每個成員的五行說明，`TAGS` 是每個成員裝得好的材料、創意程度、正式程度，`score()` 是挑候選的計分）；`index.html` 是圖鑑牆（含「挑三個候選」示範）；`img/` 是 30 張現有意象圖的縮圖。
> - **三張試作**（`outputs/style-taxonomy/trials/`，使用者已確認方向與節奏）：8bit 像素（進度匯報）、皮影戲（提案決策）、書卷刻本（人文故事）。內容為虛構示範；尚未經獨立審查。
> - **使用者指定的下一批招牌頁（2026-12-08，共 10 個成員、11 張）**：拆解製圖（先做 3D 拆解模型與 ASCII 字元圖兩種畫法）、終端機畫面、建築剖面圖、登山路線圖、博物館展牆、手繪、黑白水墨、復古卡通、紙黏土、桌遊棋盤。**每三張給她看一次**；不派子代理。模型排的順序：① 拆解製圖 3D、拆解製圖 ASCII、終端機畫面 → ② 建築剖面圖、登山路線圖、博物館展牆 → ③ 手繪、黑白水墨、復古卡通 → ④ 紙黏土、桌遊棋盤。
> - **品質標竿（2026-12-08，進行中）**：使用者問這幾張招牌頁對不對得起最強模型，模型承認只到概念草圖（每張十分鐘、一遍過、沒研究媒材、沒有獨立審查、測試環境沒載到指定字體）。使用者決定：**先重做一張當標竿（8bit 像素），做完派一位沒看過製作過程的子代理挑毛病，修完再給她看**；在標竿確認前不再用原本的水準做新的招牌頁。
> - **標竿頁已交給使用者（2026-12-08，待她比較重做前後）**：`trials/gen_px.py` 重做 8bit 像素。獨立審查（沒看過製作過程的子代理）給修正前的版本 **6／10**，主要意見：數字之間沒有因果、主角與斷橋最不顯眼、結果在主角到達前就露出、鋪板太快、對話用寬度裁切、標題破壞單一像素格、山像半成品、描邊與影子規則不一、名牌對不上節點、對話框右側空。**十條都已修**（狀態列寫明「剩」與「項」、完成條改四關、魔王牌加日期、兩個選項各帶代價；主角重畫成紅披風白上衣的側面走路、橋放大、缺口用虛線框加小怪；結果跟著主角到達才出現、每塊板 0.36 秒、對話逐字、全部不用透明度；標題用 EPX 放大維持一格一階；山重畫三階明暗；所有立著的物件整圈描邊加影子、沙地改固定抖色表、路改彎的；名牌對齊節點帶尖角、起點有小村、樹聚成林子；顏色語意固定）。**修正後的版本還沒有再審一次。**動態全長約 16 秒。頁面上同時放了重做前的截圖（`px0.html`）供比較。
> - **標竿已確認（2026-12-08）**：使用者看過重做前後，回覆「可以」。之後每一張都照這個做法：先寫下該媒材的講究 → 做 → 原尺寸截圖自己修至少三輪 → 截動態分鏡 → 派一位沒看過製作過程的子代理只挑毛病（使用者選「每張都審」，一張審一次，修完不再送審）→ 修 → 發布給她看 → 同步。**下一張做哪個要用表單問她**；製作由主代理自己做。
> - **使用者指定的這一輪（一張一張做，每張做完先給她看）**：ASCII 字元圖 → 終端機畫面 → 手繪。
>   - **ASCII 字元圖：完成並已發布**。`trials/gen_as.py`（與終端機共用 `trials/chargrid.py`）。審查給修正前的版本 **6／10**：骨架是流程圖不是拆解圖、空位被補滿所以「只有 1 台」只靠紅字、# 只填一半、板子像磚塊、`+` 到 `v` 斷開、`-` 看起來是虛線、紅色用太多、中文與數字混排錯開。**已整張重排**：四層沿同一條直軸拉開（手機、閘道、訂位服務、資料庫），第二台放右邊同一列，只有一台的那一層上面被 # 填滿、右邊只畫四個角當空位；格子改 147×36（字 26px）讓薄板上面深 3 列；實體輪廓只用連得起來的字元；單獨一個數字用全形，中文字全部落在偶數欄（程式會檢查）；標題三倍字、拿掉底線；動態改成圖一列一列印、字一個一個打，每層之間停一下，全部畫完才變紅。講究清單在 `gen_as.py` 檔頭。動態約 19 秒。
>   - **終端機畫面：完成並已發布**。`trials/gen_tm.py`。審查給修正前的版本 **6.5／10**：第 2 格只寫一個根因、第 3 格卻改三項；記憶體為什麼用完沒交代；最亮的是窗格名稱與指令，不是結論；對稱四宮格像卡片；輸出印太快；框線接點穿過頭；顏色違反自己的規則；長條的高低是分桶造成的假訊號；第 4 格不是真的欄位；行話太多；行距太緊。**已重排**：左欄是問題（發生什麼、為什麼）、右欄是解法（怎麼修、修好了嗎），兩欄各自的分割高度跟著內容；三個原因、三項修改、三項驗證同一個順序（記憶體、台數、自動重啟），紀錄第一行補上「流量三倍」；結論整列反白、`=>` 開頭，指令不加粗；設定對照的 `+` 行後面用 `#` 註解寫在修哪個原因；驗證改成有表頭的「原本／現在」對照表，數字靠右；長條改每 10 分鐘、頭尾各一列 0；加 tmux 狀態列當頁尾；窗格一開始就在、輪到才變亮；格子改 137×31（字 28px、行高 1.2 倍），中文字全部落在偶數欄（程式會檢查），文句裡的小數目改國字。動態約 22 秒。
>   - **手繪：初版做好，獨立審查進行中**。`trials/gen_hd.py`：工作坊的視覺筆記（聽到的話 → 決定 → 目標），線是程式算的手畫線，字用芫荽體（SIL OFL，npm `@fontsource/iansui`，字型檔不進 repo，下載方式寫在檔頭）。動態約 19 秒。
> - **使用者的兩個決定（2026-12-08 表單）**：
>   1. **招牌頁＝最精緻的那一版**。「簡單色塊」版之後從招牌頁減出來；每張的講究清單要標出哪幾條是簡單版可以省的（**還沒標**）。
>   2. **試作頁維持整段自動播放**。兩位審查都建議改成講者按鍵分段，使用者決定留到技能真的產生簡報時再做。之後送審時要先告訴審查者這一點。
> - **第一批三張已做完並交給使用者看（2026-12-08，待她回饋）**：拆解製圖・3D 拆解模型（`ex.html`，由 `gen_ex.py` 算座標產生）、拆解製圖・ASCII 字元圖（`as.html`）、終端機畫面（`tm.html`）。截圖檢查無溢出、無腳本錯誤；尚未經獨立審查。接著做第二批：建築剖面圖、登山路線圖、博物館展牆。
> - **做招牌頁時踩到的坑**：片段裡的 class 名稱不要用太短的通用字（`t`、`bar`），會跟外層頁面的樣式撞名；外層已改用 `trial`、`ctl`。
> - **選配外掛（2026-12-08 使用者提出，先試一個）**：成員可以選擇性接上外掛，沒有外掛時退回基本做法。外掛分兩種：放進簡報裡的程式庫（不用裝東西）與製作時才用的工具（要本機有那個軟體，例如 Blender 的 MCP，雲端環境接不到）。使用者決定**先試一個、行得通再擴大**，先試「3D 拆解接瀏覽器裡的真 3D」，程式庫的帶法**連網載入與包進檔案兩種都支援**。
> - **外掛試作已做（待使用者看）**：`trials/ex3.html`（由 `gen_ex.py` 產生）用 three.js r128 把拆解模型做成真 3D，可拖曳轉動、按鈕合起與拆開；外掛沒載入或開不了 3D 時顯示的就是平面等角圖，頁面下方會寫明目前是哪一種。`python3 build.py` 產生連網載入的 `index.html`，`python3 build.py --inline` 產生把程式庫包進去的 `index-offline.html`（約多 0.6 MB，不進版控）；程式庫放在 `trials/vendor/`。兩條路都用無頭瀏覽器測過：包進檔案時走真 3D，連不到外部網站時走退路。規格要多的三行（基本做法、選配外掛、沒有外掛時）還沒寫進任何成員的規格，等使用者確認試作後再定。
> - **其他已定**：第二個標籤的名稱定為「創意程度」；同格的 12 個不加描述詞，看圖就好；**「精緻」或「簡單色塊」是做簡報時的一個選項**（使用者的例子：同樣是顧問報告，有時用色與元素要高級精緻，有時要簡單的色塊幾何），成員與標籤不變，骨架相同、只換用色與元素的細緻度。
> - **還沒問的事**：同內容盲測要用哪一頁內容；換主角檢驗要用哪兩個主角。四項檢驗（定位不同格、同內容灰階盲測、差別在骨架、換主角）在招牌頁做完後照做；盲測要由沒看過製作過程的一方來做，到時再問子代理。
> - **做的時候要守的事**：表單問；段落同步；公開 repo 不放真實單位與人名；看到問題先修再交。性格越強的成員能裝的內容越窄，圖鑑裡每個成員要寫清楚適合講什麼、不適合講什麼。動態節奏以三張試作為準（8bit 約 8 秒、皮影戲約 8 秒、書卷刻本約 12 秒，使用者回覆「剛好」）。
>
> **前一段（2026-12-08 早｜Phase D 啟動時的交接：風格庫做齊，12 款各有特色、定位不重疊）**：
>
> - **使用者的決定（2026-12-08）**：**現在啟動 Phase D，並在新的對話進行。** 這取代 12-07「等 C.2 驗收通過再開始」的決定。C.2（v6 改版）維持進行中，兩條線並行、互不卡：C.2 仍在等下一份不同題型的真實簡報來驗收白話版草稿。
> - **D 要做什麼**：把風格庫從「4 款完整＋8 款只有名字」做成 12 款都看得到、選得出來，而且各有各的特色、彼此定位不重疊。風格庫的定位是：風格回答「氣質」，從庫裡選；「只有這個主角才有的圖形」每份簡報自己長，庫給不了。
> - **已定案的做法**：① 其餘 8 款先各做一張招牌頁放進圖鑑 `assets/style-library.html`；完整規格等某一款第一次被真實簡報選中再寫。② 新舊 12 款都要過四項檢驗（見下）。
> - **四項檢驗**：(1) 定位表——每款一句「什麼場合 × 什麼氣質」，沒有兩款同格；任一需求的推薦不超過 3 款，且說得出為什麼不是相鄰款。(2) 同內容盲測——同一頁內容 12 款各做一張，灰階縮圖遮名稱，沒看過的人要分得出來；分不出的那一對重新定義或合併。(3) 差別在骨架——款與款差在版面骨架與圖形語言，不能只差顏色與字體。(4) 換主角——同一款套在兩個不同主角上，畫面不只差在名詞。
> - **新對話的第一步（先定位，再動手畫）**：讀 `outputs/deck-architect/styles/index.json`、四份現有規格（`styles/workday.md`、`counsel.md`、`apple.md`、`illustration.md`）與 `assets/style-library.html`，針對下面四個觀察重排 12 款的定位表，**用表單請使用者確認後**才開始做招牌頁。
> - **依現行 `styles/index.json` 的四個觀察（尚未處理）**：① 「年度／週年回顧」同時列在 5 款的適用場合（顧問報告、攝影雜誌、水彩水墨、在地懷舊、摩登金）。② 文化類有 3 款（水彩水墨、書卷刻本、在地懷舊）、活潑印刷感有 2 款（孔版小誌、年輕潮流），定位相近。③ 8 款待做的風格都沿用現有 4 套動態套件，其中 5 款共用同一套，動態分不出款式。④ 沒有一款定位在工程與技術內容（最接近的是積木構成），而目前五場真實實測全是商務或技術題目。**第 ④ 點只是觀察**：風格庫是給各種題型用的，不能只照一位使用者的用法定；要不要換掉或合併清單裡的款式，由使用者決定。
> - **開工時要用表單問使用者的事**（每題要能單獨看懂；一張放不下就分幾張）：12 款清單要不要調整（合併相近的、補一款工程技術向）；同內容盲測要用哪一頁內容；換主角檢驗要用哪兩個主角；這一輪要不要用子代理（使用者規定**每次開工都問**，並說明用量）。
> - **做的時候要守的事**：用現行技能（v5.3.1 加 12-06 的工程修補）做招牌頁，白話版草稿還沒取代現行版；所有問題用表單問；每個段落結束同步 `STATUS.md`、`LOG.md` 並推到 `presentation-skill-generation`；公開 repo 不放真實單位、人名、專案名；獨立檢驗（盲測）要由沒看過製作過程的一方來做；看到問題先修再交。
> - **相關檔案**：`ROADMAP.md` D 列（完成條件）、`CANDIDATES.md`（還沒升級成規則的教訓）、`inputs/v6-revision-proposal.md`（為什麼只補款式擋不住「同一個模子」）、`references/samples.md`（樣張做法）。
>
> **前一段（2026-12-06｜實測 #2 第三輪重做收尾 × v6 改版方向定案 × 底盤四項客觀檢查與列印修補落地 ✅）**：
>
> - **發生了什麼**：使用者對實測 #2 既有成品的風格不滿意，改在另一個環境、用另一個模型把同一份簡報整份重做成 21 頁，逐頁回饋約 20 輪（真實檔案與成品全在 repo 外，公開 repo 零寫入）。收尾時使用者問「技能該怎麼改，才不會過擬合或欠擬合，又讓任何模型都做得好」，並拿另一個模型的評審意見來對照。
> - **定案的改版方向（四塊，詳 `inputs/v6-revision-proposal.md`）**：① 看不見的工程層共用並自動硬驗，看得見的外殼每份簡報自己定；② `SKILL.md` 用白話重寫，並用「每個角色實際要讀的字數」設上限；③ 流程收斂成三段（對故事與骨架 → 一到三頁樣張 → 展開、獨立審查、修完再交），子代理改條件選配；④ 判斷類規則走「候選池 → 跨題型升級」，審查改成要指著截圖舉證的四題（換主角、瞇眼、重複、動線）。
> - **使用者的決定**：子代理**每次開工都用表單問一次**，並說明用量。
> - **本輪已落地的工程修補（零新關卡）**：`assets/shell.css` 列印分頁（多頁 PDF 不再疊成 1 頁）；`scripts/check.mjs` 修掉 `--pdf` 後手機實測誤判，並新增四項客觀檢查——PDF 頁數等於投影片頁數、禁用詞全文掃描（含隱藏區塊、備註、無障礙標籤；清單讀自同資料夾 `storyboard.yaml`，不寫進 `deck.html`）、文字互相重疊、`meta.min_font` 可調字級下限；`references/motion-system.md` 補兩個寫頁面會踩到的底盤行為。驗證：5 份 repo 範例＋21 頁真實簡報重跑，PDF 頁數全對、重疊 0 誤報、`--pdf` 與 390px 檢查同跑全過；重打包 `outputs/deck-architect.skill`（87 檔，373.0 KB，與原始碼逐檔 SHA-256 一致）。
> - **同日第二段（使用者要求四件都推進）**：① 白話版草稿第一段改寫，明寫**問答不設輪數與題數上限**（使用者指出「審查四題」不能被誤讀成問答上限；四題只給審查成品的一方用）；② `assets/runtime.js` 新增 `--motion-tempo`（一個倍數調整全部預設時長，明寫的值與操控互動不受影響）並讓跨頁變形複本帶上子孫元素的版面與外觀（偽元素仍帶不走）；③ `inputs/v6-references-rule-audit.md` 盤點約 128 行數字規則，分成腳本已驗／原則／元件容量／風格偏好或事故補丁／與實測衝突五類，**尚未動 references**，建議先只改「與實測衝突」那一類；④ **驗收白話版草稿延後**：使用者目前沒有其他題型的真實簡報需求，用模擬題目驗收會有誤差，改為等下一份不同題型的真實簡報出現時，當作第一次跨題型驗收；⑤ 今天的 21 頁簡報已派一位沒看過製作過程的審查者照四題審查（使用者同意用一個子代理），結果另記。
> - **同日第三段（獨立審查完成）**：一位沒看過製作過程的審查者照四題加承接、換色審完 21 頁，列出 8 項嚴重問題。不需要新資料的已全部修掉並重新發布（含製作方自己引入的一個樣式撞名錯誤）；需要使用者決定的 6 項已用表單詢問。**四題的第一次實測結果**：瞇眼最好用；換主角太容易靠專有名詞過關；重複鑑別力最低且與承接方向相反；動線受限於材料。已依結果改寫 v6 草稿的審查題（逐頁四題＋整份四題），並新增跨頁一致、目標對照兩題，詳 `CANDIDATES.md`。`check.mjs` 另補「開跑前清掉舊分鏡與舊截圖」。
> - **2026-12-07（使用者回覆審查後的決定）**：簡報依決定修改並重新發布（一頁的主數字改成落地結果、拿掉一欄會引來追問的數字、為一組名詞補上所屬關係；三張留框頁與負責人位置維持）。**references 這一輪不改**：使用者問「改了會不會過擬合」，逐條重看後更正盤點文件——五條裡真正衝突的兩條已用放寬（可調倍速、可調字級下限）處理完，另三條是初版分類錯誤或只有單一反例，不動。判斷方式記在 `inputs/v6-references-rule-audit.md`：放寬成可調的預設值不會過擬合，依一份簡報的反例改寫規則才會。
> - **2026-12-07 晚（Roadmap 定位）**：使用者決定把 **C.2 改回「進行中」**——實測 #2 驗證未達「使用者覺得比原本的做法好」，v6 改版併在 C.2，驗收通過才收官。**Phase D 討論中**：使用者說明風格庫的原意是「面對不同類型的簡報，有一個 library 讓使用者參考、選出最適合的一款，所以要做齊，以後才不會都做出同一個模子」。模型的看法：這個目的成立，風格庫要做齊；但只補款式擋不住「同一個模子」，還要加「主角母題」這一層與「同一款風格套兩個主角要長得不一樣」的檢驗。**使用者已決定**：① 其餘 8 款先各做一張招牌頁進圖鑑，完整規格用到再寫；② 新舊 12 款都加驗收標準「同一款套在兩個不同主角上，畫面不只差在名詞」；③ **D 等 C.2 驗收通過後才開始**；④ **12 款要各有各的特色、彼此定位不重疊**（檢驗方式已寫進 `ROADMAP.md` D 列）。**D 開始時要先處理的三個觀察**（依現行 `styles/index.json`，尚未動檔案）：「年度／週年回顧」同時出現在 5 款的適用場合；文化類有 3 款、活潑印刷感有 2 款定位相近；12 款共用 4 套動態套件，動態目前分不出款式；另外，沒有任何一款定位在工程與技術內容，而目前五場真實實測都是商務或技術題目。
> - **現在的位置與下一個動作**：C.2 進行中，卡在等下一份**不同題型的真實簡報**（用白話版草稿跑，當作 v6 驗收）。在那之前技能這邊沒有該主動推進的工作；可做但未排入的工程項目見 `CANDIDATES.md` D 節（每步一格的分鏡、元素出現順序清單、樣式撞名檢查）。
> - **新增的檔案**：`inputs/v6-revision-proposal.md`（合併版提案）、`outputs/deck-architect-v6-draft/SKILL.md`（白話版草稿，6.9 KB／約 1,640 中文字；**尚未取代現行版**）、`CANDIDATES.md`（候選清單）。
> - **下一步（待使用者決定）**：① 用兩個不同能力的模型 × 三種題型驗收白話版草稿，通過才取代現行 `SKILL.md`；② 逐條檢查 references 裡的數字規則，分出原則與事故補丁；③ 決定題型清單並為每種題型準備兩份風格不同的去敏範例；④ 兩個待決定的工程項目（進場動畫時長改讀 CSS 變數、跨頁變形複本複製更完整的樣式）。
> - **已知未處理**：`examples/annual-section` 在修補前後都有 3 項對比不足，是既有問題。
>
> **前一段（2026-12-05｜`deck-architect` v5.3.1 實測 #2 Hold-out 瑞士旗艦全冊 11 頁升級交付完成 ✅；三線真實簡報全數交付完成 ✅）**：
>
> - **實測 #2（v5.3.1 Hold-out 全冊 11 頁瑞士極簡旗艦版升級交付 ✅；課級年度成果與次年規劃匯報 × 向副總級高階主管）**：
>   - 承接 12/03 v5.2 初版交付後的使用者深度審美與閱讀回饋，於 **v5.3.1** 下執行完整根因回溯與 4 輪活體精修：① 徹底拔除主畫布週報進度 `%` 與 AI 制式卡片感，三套去 AI 味視覺世界（插畫編輯／瑞士海報／白棚極簡）活體比稿後鎖定**高留白瑞士包浩斯亮棚旗艦風（畫廊白 × 水藍 × 鉻黃 × 醇墨、全程零暗黑底、零細框儀表板）**；② 嚴格將「推動架構（去案例純策略）」、「當年實績（關鍵英雄頁＋待補成果位）」、「次年完整閉環（補齊盤點起點＋專屬追蹤平台主軸、移除多餘產能雜訊）」拆頁敘事；③ 全冊導入**正文 `≥24px` 強制易讀律**（瀏覽器實測全 11 頁 DOM／SVG 與 8 組互動抽屜 **0 處 `<24px`**，以減字換大氣量體）。
>   - **獨立全冊只讀 Critic 抓出 1 項高價值底盤 P0 真 Bug（待回補技能底盤）**：`shell.css` 中 `#stage > .slide { position: absolute; inset: 0; }`（權重 `1,1,0`）覆蓋了 `@media print .slide { position: relative; break-after: page; }`（權重 `0,1,0`），導致 Chromium 列印 PDF 時全 11 頁疊縮成 1 頁；於本案 `deck.css` 以高權重 `@media print` 修補並以 `pdfinfo` 與 `pdftoppm` 逐頁目視確認 **11/11 頁滿版 1920×1080 向量 PDF**。
>   - 實測指標：`lint.py` **0 錯誤**、`check.mjs --jpg --motion --pdf` **11/11 頁 0 錯誤 0 警告**、**9/9 項動態與列印檢核全過**（67 條 SVG 描線／20 處方向揭露）、全冊正文 `≥24px` 零違規、全場 0 禁用詞、0 週報 `%` 外洩；交付離線 `deck.html`（291 KB）、11 頁 `deck.pdf`（1.58 MB）與一鍵下載頁（真實檔案全留 repo 外 `~/decks/`）。詳情去敏記於 `LOG.md`。
> - **`deck-architect` v5.3.1 互補升級與重打包（2026-12-03，原則 #54–#55，承接同日 v5.3 `ff30494` 原則 #51–#53，零新關卡、零過擬合機械硬錯）**：
>   - 去敏紀錄見 `inputs/v531-interaction-encoding-review.md`（與 `inputs/v52-multi-run-first-principles-review.md` 互補合流），補齊 4 項高槓桿能力：① **Gate 1b `≤10` 行 ASCII 視覺線框（明寫每區視覺載體）＋條件式 3 行 `slide_plan.interaction` 契約**（僅互動頁填 `default_focus`/`clickable_vs_static`/`group_merge`，`lint.py` 驗證型別，靜態頁 0 警告 0 負擔）；② **自明視覺編碼三律補完（刻度等比真實＋狀態色點直嵌既有統計文字）× 軟性視距字級階梯**（遠距會議室投影 vs 桌面自讀，純 Builder 先驗＋Critic 目視複核）；③ **`0-step` 全頁閱讀拍序契約**（`references/motion-system.md`：自由畫布依 `zones 1→2→3` 切 3–4 大拍、大拍距 `≥350–500ms`，禁同秒齊發）；④ **零腦補推論護欄**（空白格／未定義符號／跨檔同名只列事實不猜負面狀態）× **兩項條件協議**（上傳色稿／母簡報時 Recon 產出 OKLCH 裝飾原色＋`≥4.7:1` 文字色雙軌表；`製作節奏 = 定期更新` 時資料抽離為單一頂層 JSON 並預留可選 `%` 自動重算）。
>   - 驗證與重打包：`SKILL.md` description **`731 / 1024 UTF-8 bytes`**；`tabs: false`（含 `--sheet` 預覽與商務元件去 `.stabs`/`.tabbed`）＋`slide_plan.interaction` 正反向單測與無頭 Chromium CDP 實測全過；6 份 repo 範例＋`v4-alive-demo/brief.md`＋本案真實 `storyboard.yaml` 零回歸；`v48-regression` 全動態實測（`5.12:1`、12/12 動態）通過；重打包 `outputs/deck-architect.skill`（**87 檔，363.7 KB**，零 `__pycache__`，SHA-256 逐位元一致）。
> - **`deck-architect` v5.3（2026-12-03 `ff30494`，原則 #51–#53，已 100% 保留於 v5.3.1）**：頁面角色分級（`filled`/`placeholder`/`transition`/`delegated`）× 主管鎖序分流 × 多批增量偵察防雷（`pre-flight-batchN.md`、異常只報警不擅改）× Round 0 可轉 PPTX 傾向旗標；抽象海拔鎖（`governance`/`org-value`/`project`/`technical`）× 兩層語氣分離 × 既有親筆摘要優先權；零元文字律 × 比例圖文同格綁定與同排同尺度律 × 1920 大舞台主角佔比目視檢核；`chapters[].tabs: false` 原生隱藏系統 `#tabs`。
> - **實測 #1（跨單位 AI 推動例會 × 集團高階主管首次列席，標準模式｜Round 0 → Gate 3 全 15 頁交付＋全 15 頁原生可編輯 PPTX 轉換驗證完成 ✅）**：
>   - 4 批共 6 份原始附件＋1 份遠端看板參考專案 100% 偵察子代理隔離解析，交付 100% 離線 `deck.html`（2.3 MB）、1920×1080 `deck.pdf`（5.5 MB），並完成 Phase E 先導實測：**整份 15 頁轉為 100% 原生可編輯 `.pptx`（303 KB、1,056 原生形狀、353 文字框、84 原生跳頁超連結、15 頁講者備註、第 3–15 頁 0 點陣貼圖、+12% 字寬檢測 0 溢出 0 碰撞）**，真實檔案全留 repo 外 `~/decks/`。
> - **實測 #3（跨團隊緊急高階行動總覽 × 固定每週更新，標準模式｜Round 0 → Gate 3 全 6 頁交付完成 ✅）**：
>   - 6 份附件＋2 份遠端看板參考專案隔離偵察；交付離線 `deck.html`（424 KB）與 `deck.pdf`（3.9 MB），`lint.py` 與 `check.mjs` 皆 0 錯 0 警（`4.64:1`、9/9 動效全通）、Critic **6/6 PASS**。
> - **整體下一步**：優先修補本次實測 #2 抓到的 **`shell.css` `@media print` 選擇器權重導致多頁 PDF 疊成 1 頁之底盤 Bug**（與 `check.mjs --pdf` 自動驗證 PDF 頁數等於投影片頁數），接著推進 **Phase D（補齊其餘 8 款風格）** 或 **Phase E（原生可編輯 PPTX 獨立技能與搬進 `skills/` 全域安裝）**。
>
> **前一段（2026-11-30｜`deck-architect` v5.2：多附件標準模式多頁真實壓測收官 × 4 項第一性原理精煉 ✅）**：
>
> - **實測情境（完全去敏，真實檔案獨立存於 repo 外工作區，公開 repo 零寫入）**：以一份真實「5 頁跨團隊技術業務架構審查提案（`stage_mode: pitch`、`delivery: talk`、`sensitivity: true` 具跨課既有系統歸屬敏感度、無封面無拍板頁、全程中途補傳 5 份原始附件含 Markdown／寬扁架構圖 PNG／重複檔／頁面契約檔、超過 20 輪動態收斂）」完整跑通 `Round 0 → Gate 1a → Gate 1b → Gate 2a（counsel × workday 並行活體比稿）→ Gate 2b（workday 2 頁定版活範本＋去套框抗疲勞重構）→ Gate 3（全 5 頁構圖零重複組裝＋HTML 295 KB 與 PDF 3.0 MB 交付）`。
> - **實戰驗證亮點**：
>   1. **v5.1 三段隔離經受極限考驗**：5 份原始附件 100% 由偵察官子代理隔離讀取（甚至靠 SHA-256 當場攔截使用者誤傳的重複檔），43 則碎片全由 `fragments.py` 原子追加零重讀，主對話深聊 20+ 輪依然清醒零退化。
>   2. **Gate 2a 真實頁比稿＋Gate 2b 定版防走鐘價值兌現**：在僅 1–2 頁的低成本階段即抓出「抽象概念圖 vs 真實主頁＋分頁結構」的心智落差、卡片內套框視覺疲勞與抽象名詞過多問題，並交付最低對比 **`6.28:1`**、0 錯誤、5 頁空間構圖全異質的離線 HTML 與 PDF。
> - **v5.2 四項第一性原理精煉落地（原則 #48–#50，零新關卡、零過擬合機械硬錯）**：
>   1. **Gate 1a 去內部術語 ＋ 成熟度分級（`references/grill.md`）**：對使用者嚴禁外露技能內部術語（「重點碎片」「標竿盲點」「Out of Scope」一律轉白話）；早期方向／架構對齊期將未定執行細項預設收進 `notes` 一句確認，不逐條審問拖複雜。
>   2. **Gate 1b 核心頁 3 行空間預覽 ＋ 講者試唸原則 ＋ 雙軌策略（`references/{grill.md,presentation-rules.md}`、`SKILL.md`）**：核心架構頁先對齊 3 行空間結構再派 Builder；畫布砍修飾形容詞與無畫面黑話、規則數字與路由歸 `notes`；說理對比頁改視覺流程形狀，工程參考圖重繪頁保核心拓樸不盲砍成空殼。
>   3. **單層容器抗視覺疲勞（One-Border Depth）＋ 相鄰頁空間主軸異質律（`references/visual-guidance.md`、`styles/workday.md`、`SKILL.md`）**：卡片內部條列採 `1px` 細線與開放圓點（禁止框內再套灰底小框），底部階段條採開放細線，並強制相鄰頁切換空間構圖軸向；同步對齊 `workday.md` 三階字重呼吸。
>   4. **遠端預覽與交付工程慣例（`SKILL.md`）**：預覽卡片一律直開目標 `deck.html`（禁巢狀 `<iframe>`）；背景服務採支援 `HEAD` 之多執行緒常駐伺服器提供 `Content-Disposition: attachment` 一鍵下載頁，並與阻塞式表單分開回合避免中斷。
> - **驗證與重打包**：`SKILL.md` description 為 `729 / 1024 UTF-8 bytes`；重打包 `outputs/deck-architect.skill`（**87 檔，358.4 KB**，零 `__pycache__`，解壓後與原始碼 SHA-256 逐位元一致）；全庫自動化掃描確認零真實內部資訊外洩。
> - **下一步**：快速模式（11/29）與多附件標準模式（11/30）雙軌真實壓測均已完整過關並收斂至 v5.2；正式推進 **Phase D（補齊其餘 8 款風格與主題配對）** 或 **Phase E（按 `E` 改字回寫、獨立可編輯 PPTX 轉換技能與評估搬進 `skills/` 全域安裝）**。
>
> **前一段（2026-11-30｜`deck-architect` v5.1.1：修補 11/29 實測兩項小瑕疵並重打包 ✅）**：
>
> - **本輪修補（v5.1.1）**：
>   1. **`scripts/lint.py` 多章總覽與純 1 頁 `section` 頁數算術修補**：追蹤非附件 `pillars`／`status-table` 總覽頁數量與其涵蓋章節，`min_needed` 改算「`封面 + 目錄 + 總覽頁數 + 未被總覽涵蓋章數`」，徹底消除 `meta.format: section`、`meta.toc: none`、`pages: 1`（或 2 頁狀態總覽）的假 `[WARN] meta.pages`，同時完整保留正常多頁簡報與混合簡報低估頁數的警告，且不讓附件總覽頁繞過主線預算。
>   2. **`SKILL.md` 遠端單檔 HTML 交付指引**：於 Gate 3 交付步驟補明遠端／雲端沙盒環境遇含 Base64 圖檔的大體積單檔 HTML 時，優先以可互動預覽下載連結（含 `Content-Disposition: attachment` 下載按鈕）或經授權雲端上傳交付，不以純文字貼出原始 HTML；同步更新版本標記至 `v5.1.1`（frontmatter `description` 為 `720 / 1024 UTF-8 bytes`）。
> - **驗證與重打包**：
>   - 6 項 v5.1.1 專項單測全過（1 頁 `section` `pillars` 0 誤報、2 頁 `section` `status-table` 0 誤報、正常低估頁數照警、混合簡報低估照警、附件 `pillars` 不繞過預算、`SKILL.md` description 長度）；6 份既有範例（`v48-regression`、`v45-modular-demo`、`v44-keynote-demo`、`v4-alive-demo`、`v4-demo`、`annual-section`）＋ `v4-alive-demo/brief.md` 零回歸；`v48-regression` 重跑 `lint.py`＋`assemble.py`＋`check.mjs --motion` 全 12 項動態與對比（`5.12:1`）通過。
>   - 重打包 `outputs/deck-architect.skill`（**87 檔，356.4 KB**，零 `__pycache__`，解壓後與原始碼 SHA-256 逐位元一致）。
>
> **前一段（2026-11-29｜`deck-architect` v5.1 首份真實快速模式端到端實測首稿定案 ✅）**：
>
> - **實測情境（去敏摘要）**：使用者帶入 1 份真實的「純 1 頁、內部群組自讀（`delivery: read`、`meta.format: section`、`meta.toc: none`）、活動籌備經驗分享」快速模式需求，完整跑完 `Round 0 → Gate 1b 前置對焦 → Contract Scribe 子代理 → ⛔ Gate 1b 一次簽核 → ⛔ Gate 3 乾淨 Builder 子代理直出`。所有真實素材與成品獨立置於 repo 外工作區，公開 repo 零寫入。
> - **v5.1 實戰驗證結果（首稿 Draft 1 一次過關）**：
>   1. **三段上下文隔離零膨脹**：主代理全程未載入主柱二規格、未重讀碎片簿、未手寫 YAML/HTML；`scripts/fragments.py` 單行原子寫入 9 則原話碎片；Contract Scribe 子代理獨立產出 `brief.md`（0 錯 0 警）與 `storyboard.yaml`（0 錯）並僅回傳 ~350 tokens 摘要與 1 處中欄密度取捨；Gate 3 乾淨 Builder 子代理獨立完成 `illustration` 亮底無字水彩手繪底圖生成、OKLCH 配色驗證、單檔組裝、`check.mjs --jpg --motion --pdf` 體檢（最低像素對比度 `4.94:1`、9 項動態實測全過）與兩輪截圖目視微調，使用者檢視首稿即拍板定案。
>   2. **顧問重構＋防被動同意實測有效**：將使用者 4 塊不等量筆記重構為「三欄等寬流程推進＋底部貫穿同步護欄」單軸架構，並在 Gate 1b 主動暴露中欄密度風險，促成使用者自主拍板精簡中欄配對換三欄等寬留白與改用亮底 `illustration` 風格。
> - **實戰抓到的 2 點小改進（已於 v5.1.1 修補）**：
>   1. `scripts/lint.py` 純 1 頁 `section` 誤報 `[WARN] meta.pages`（已修）。
>   2. 遠端 VM 環境大體積單檔 HTML 匯出指引（已補入 `SKILL.md` Gate 3）。
>
> **前一段（2026-11-28｜`deck-architect` v5.1：前兩步 Round 0 → Gate 1b 零減輪上下文 100% 隔離升級 ✅）**：
>
> - **背景**：使用者檢視 v5.0 後追問「前兩步（Round 0 → Gate 1a → Gate 1b）會不會因為使用者附件資料或進行太多輪導致對話上下文過多？能否在**不減少任何對話輪數**的前提下調整？」。經拆解確認：10 輪純顧問文字對話僅佔 ~6K–10K tokens，真正撐爆主對話的是三件重活（直讀原始附件 30K–120K+ tokens、每輪重讀覆寫 `fragments.md` 的 `O(R²)` 歷史副本、Gate 1b 載入形狀規則與範本手寫長 YAML 並跑 `lint.py` 迴圈）。使用者經互動表單拍板**三項全上＋100% 原始附件絕對隔離（無論檔案大小或格式）**，正式升級為 **v5.1（原則 #47）**：
> - **v5.1 三大隔離落地（顧問對話輪數 0 刪減）**：
>   1. **100% 原始附件絕對隔離（Pre-Flight Recon Subagent ＋ `templates/pre-flight.md`）**：只要使用者提供任何既有檔案或附件（**無論檔案大小或格式**，含中途補檔），主代理**嚴禁直接讀取原始附件**；一律派乾淨只讀偵察官子代理讀完全部附件寫入 `decks/<name>/pre-flight.md` 並以 `fragments.py add` 寫入初始原話種子，Round 0 僅回傳第 1–3 節客觀事實摘要（≤600 tokens），第 4 節舊稿結構診斷延後至使用者說完「心中的講法」後才動用（守住原則 #40 防錨定）。
>   2. **`scripts/fragments.py` 零重讀原子 CLI（`add` / `star` / `list`）**：取代主對話每輪 `view_file`＋整檔覆寫 `fragments.md`；腳本在磁碟端自動重讀最新內容（100% 保留使用者手動編輯、自動清除範本 `<...>` 佔位符並遞增 `#N`），終端僅回傳 1 行確認（~15 tokens），徹底消滅多輪 `O(R²)` 全文歷史副本。
>   3. **Gate 1b 契約起草子代理（Contract Scribe Subagent）**：主代理完成多輪細節減法對焦後，將已拍板決策包交給乾淨上下文 Contract Scribe 子代理讀取 `pre-flight.md`、`fragments.md`、`content-shapes.md`、`presentation-rules.md` 與範本，起草去重版 `brief.md`（~14 欄）與 `storyboard.yaml`（`slide_plan`）並自修 `lint.py` 至 0 錯，僅回傳 `--outline` 逐頁清單與軟提醒摘要（≤500 tokens）給主代理送簽。
> - **驗證**：
>   - `v5.1` 專項單測全過（`scripts/fragments.py` 新檔建立、範本佔位符剝離、磁碟手動編輯保留、冪等標星 `⭐` 與缺號提醒、`list` 單行摘要；`templates/pre-flight.md` 五節結構與第 4 節防錨定護欄；`SKILL.md` frontmatter `description` 為 `718 / 1024 UTF-8 bytes`），且 `v5.0` 全套單元與無頭瀏覽器契約測試零回歸通過。
>   - 重打包 `outputs/deck-architect.skill`（**87 檔，356.1 KB**，零 `__pycache__`，解壓後與原始碼 SHA-256 逐位元一致）。
> - **下一步**：拿下一份真實簡報需求驗證 v5.1「多輪深聊零膨脹 × Draft 1 首稿即驚豔」體驗，或推進 Phase D（其餘 8 款風格）／Phase E（獨立原生可編輯 PPTX 轉換技能）。
>
> **前一段（2026-11-28｜`deck-architect` v5.0：真實高密度商務簡報端到端壓測 × `/grill-me` 第一性原理淨負複雜度重構 ✅）**：
>
> - **背景（去敏摘要）**：以一份高難度真實高階主管商務簡報（需在極少頁數內同時講清「全年戰術大幅收斂、跨組矩陣分工、多領域落地實證與下年度閉環路線」）完成首輪完整端到端實戰壓測，對照三份前序審計報告進行零包袱獨立實證審查（量測證實第三份前序報告擬加的字級區間、套框層數與右左色塊佔比三條機械公式會誤殺使用者最滿意的黃金定稿頁與內建配方），並透過 **5 輪 `/grill-me` 互動表單**清空全部設計樹分支，正式升級為 **v5.0（原則 #41–#46）**：
> - **v5.0 六大改造落地**：
>   1. **透明 5 道關卡 ＋ 雙互動鐵律**（`SKILL.md`、`references/grill.md`）：Round 0 必亮出全程 5 關路線圖（`Gate 1a → 1b → 2a → 2b → 3`）；每次進關第一句話必先講明「本關目的與使用者只需確認哪幾點」；每關結束必透過互動表單獲明確同意才過關，嚴禁偷跑跳關。
>   2. **去重契約 ＋ 7 類 `slide_plan` ＋ 軟性控字**（`templates/{brief.md,storyboard.yaml}`、`scripts/{deck_model.py,lint.py}`、`references/content-shapes.md`）：合併原 `1b + 1c` 為單一 `Gate 1b`；`brief.md` 瘦身至 ~14 個承重欄（向後相容舊版 v4 brief）；`storyboard.yaml` 導入 `slide_plan`（7 類 `job`：`magnitude|delta|mechanism|triage|demo|resonance|scaffold`、`reveal`、`zones ≤ 4`、`visual_encoding`、`anchors`）；`lint.py` 允許補充口徑與 `limitations` 放 `notes`/`appendix`，非豁免頁超出 `anchors` 僅發軟性 `[WARN]` 交單輪 Critic 複核，絕不設死硬字數 `[ERROR]`。
>   3. **關鍵 1 頁真實內容 3 風格並行活體比稿（`Gate 2a`）＋ 1 輪防走鐘確認（`Gate 2b`）**（`references/samples.md`）：`Gate 1b` 表單最後一題先以文字確認想看的 3 個風格方向（保留磁碟 `style-library.html` 選看）；`Gate 2a` 派 3 位乾淨 Builder 子代理拿最關鍵 1 頁真實內容並行畫活體 HTML 比稿＋結合與混搭建議；無論單選或混搭，`Gate 2b` 必花 1 輪確認合成的 `deck.css` 與定版活範本（1–2 頁）沒走鐘才展開全場。
>   4. **解鎖 4 款就緒風格表面死禁令（完整保留 4 `ready` ＋ 8 `planned` 共 12 款）**（`styles/{index.json,color-system.md,counsel.md,workday.md,apple.md,illustration.md}`、`templates/deck.css`）：移除全頁 `900` 粗黑、零圓角、零陰影、禁第二焦點色等表面死禁令，建立三階字重呼吸、溫潤畫廊紙面微層次、雙語意主色分工、75–20–5 色彩面積平衡與 `airy`／`structured` 雙密度語法。
>   5. **全風格統一「從容慢板」敘事動效 × 正交防破梗 `data-step`**（`assets/runtime.js`、`assets/modules/motion/*-kit.js`、`references/{motion-system.md,visual-guidance.md}`）：描線／生長預設 `860–980ms`、群組交錯預設 `220–260ms`、因果演變舊態停頓 `≥600ms`、曲線 `cubic-bezier(0.22, 1, 0.36, 1)`；操控互動維持 `~200ms` 即時跟手；`talk`/`discuss` 單頁具 ≥3 個依序推導區塊即啟用 `data-step`（≤5 拍）防破梗。
>   6. **100% 子代理隔離 ＋ 4 大底盤真 Bug 清零 ＋ 純工程 `check.mjs` ＋ 乾淨收尾在 HTML**：廢除 `≤6 頁主代理手寫`；修復 `assemble.py` 單頁 CSS 註解內逗號切壞選擇器、`runtime.js` 首頁微任務搶跑漏接 `deck:slideenter`、`data-step` 巢狀隔離與 `revealDelay (340ms)` 同步、`shell.css` `#stage > .slide` 絕對定位提權；`check.mjs` 新增 `.slide` 定位與 `<g data-draw>` 硬擋、刪除湊原語配額、測遍全場每一頁 `data-step` 並輸出 `check/filmstrip-sXX.jpg` 分鏡條；核心常駐文件（`SKILL.md`＋4 份核心參考檔）由 `104.4 KB` 去重瘦身至 `49.1 KB`（**−53.0%**）；交付乾淨收尾在 HTML 與 PDF（需可編輯 PPTX 時引導開啟新對話獨立轉換）。
> - **驗證**：
>   - v5.0 專項單元與無頭 Chromium 契約測試全過（CSS 註解逗號作用域、瘦身 `brief.md` 與舊版 v4 brief 相容、`slide_plan` 軟漂移提醒與 `scaffold` 豁免、`notes` 口徑放行、多頁巢狀 `data-step` 與 `filmstrip-s01/s02.jpg` 產出、`<g data-draw>` 與 `.slide` 定位覆寫負向攔截）。
>   - 全 5 份 v4 回歸簡報（`v48-regression` `5.12:1`、`v45-modular-demo` `4.84:1`、`v44-keynote-demo` `4.53:1` 雙步進頁全檢、`v4-alive-demo` `4.70:1`、`v4-demo` `4.81:1`）＋ `v4-demo/samples --sheet` 全部 0 錯誤通過。
>   - 重打包 `outputs/deck-architect.skill`（85 檔，**350.8 KB**，較 v4.10.2 淨減 28.7 KB，`SKILL.md` description `678/1024 bytes`，零 `__pycache__`，SHA-256 逐位元一致）。
> - **下一步**：拿下一份真實簡報需求驗證 v5.0「Draft 1 首稿即驚豔」體驗，或推進 Phase D（其餘 8 款風格）／Phase E（獨立原生可編輯 PPTX 轉換技能）。
>
> **前一段（2026-11-27｜`deck-architect` v4.10.2：第二組回放的 4 項修補 ✅）**：
>
> - **使用者決定**（互動表單，四題都選推薦）：推薦不是使用者版本時補「你的版本＋補弱點」選項；Round 0 固定問架構硬限制、診斷延後到使用者說完講法；lint 與目錄頁兩個工具都修；修完直接拿真實簡報 PK。
> - **v4.10.2 改了什麼**（原則 #39–#40）：
>   1. 推薦的不是使用者的版本時，選架構那一題附「你的版本＋補掉最弱點」選項、寫出使用者版本好在哪；推薦依據的前提還沒驗證，就先問或寫成條件句（`references/grill.md` 節點群 B 第 8 項、`references/structure.md`、`SKILL.md` Step 1a 第 4 步）。
>   2. Round 0 用一題複選事實題問架構硬限制（誰上台、誰能要求改結構、頁數上限含不含封面與目錄、指定模板或章節、會後寄不寄），標準與快速模式都問；節點群 A 第 5a 項改為追問其餘（`grill.md`、`contexts.md`、`SKILL.md`）。
>   3. Round 0 只給事實，結構診斷與 Agent 的看法等使用者說完心中的講法再給（`grill.md` 原則 4 與 Round 0、`SKILL.md`）。
>   4. `lint.py` 的 brief 欄位比對接受 `**欄位**（說明）：` 與 `**欄位：**` 兩種寫法；storyboard 新增 `meta.toc`（`auto`／`none`／`agenda`／`per-chapter`）覆寫自動目錄，`lint.py` 驗證值並在頁數算術與 `--outline` 跟著算（`scripts/{deck_model.py,lint.py}`、`templates/storyboard.yaml`、`references/presentation-rules.md`）。
> - **驗證**：
>   - 5 份範例 storyboard lint 與改版前一致；`v4-alive-demo/brief.md` 0 錯 0 警；四份回放 brief 的 lint 結果與改版前一致。
>   - 欄位寫法：示範 brief 改成兩種新寫法後，舊版 lint 報 2 個假錯誤，新版通過。
>   - `meta.toc`：`v48-regression` 副本預設仍 9 頁、無目錄頁；`agenda` 10 頁、1 頁目錄；`per-chapter` 11 頁、2 頁目錄，與 lint 頁數算術一致；非法值報錯。
>   - 重打包 `outputs/deck-architect.skill`（85 檔，379.5 KB，零 `__pycache__`，解壓後與原始碼逐檔一致）。
> - **下一步**：使用者提供一份近期真的要講的簡報需求，從 Step 1a 跑到成品（真實 PK）。真實資料不進公開 repo，只記去敏的過程與發現。
>
> **前一段（2026-11-27｜v4.10 第二組回放 v1 四案 ✅）**：
>
> - **和前一段的關係**：同一天兩個對話各自回放了 v1 四案。前一段是第一組（`inputs/v1-replay-v410.md`，已據此發布 v4.10.1）；這一段是第二組（`inputs/v410-replay-run2.md`），案例改寫與扮演設定不同，原始表單與 brief 都留在 `inputs/replay-v1-cases/`，可以重跑。
> - **做法**：每案派全新 agent，只拿到 v4.10 技能與使用者第一則訊息，跑 Round 0 到關卡 1a；Claude 照開跑前寫好的 `inputs/replay-v1-cases/persona.md` 扮演使用者。
> - **結果**：
>   - 和第一組一致：四案在關卡 1a 的骨架都和已知正確架構一致，沒有一案要在 1a 之後推翻。
>   - Round 0 都先問了心中的講法並列為候選 A；標準模式最晚第 2 輪問齊架構硬限制，兩案做了給主管的問卷。
>   - 到關卡 1a：標準模式 4–5 輪、16–19 題；快速模式 3 輪、9 題。
> - **v4.10.1 還沒處理的 4 項發現**：
>   1. 推薦偏向 Agent 的版本：標準模式三案都沒推薦使用者版本，其中兩案使用者版本才是已知正確；第一組的案一、案二也一樣。兩組合計 4 次，都要靠使用者反駁。
>   2. Round 0 先給結構診斷會錨定使用者；技能沒寫清楚診斷該在什麼時候給。
>   3. lint 欄位比對漏抓 `**欄位**（說明）：`。
>   4. 目錄頁由章數自動決定，不能手動指定。
> - **已由 v4.10.1 處理主因**：快速模式漏問總覽頁數，主因之一是當時的「≤5 題」上限；仍建議 Round 0 固定一題架構硬限制複選題。輪數建議維持。
> - **下一步**：使用者已用表單拍板，修補見最新接手點（v4.10.2）。
>
> **前一段（2026-11-27｜`deck-architect` v4.10.1：v1 四案盲測 4/4 命中 ＋ 修正快速模式題數上限矛盾與碎片簿 Matt 原文規則 ✅）**：
>
> - **已完成 v1 四案虛構化全新上下文盲測回放（`inputs/v1-replay-v410.md`）**：
>   - 四案完全去敏改寫為虛構情境（綠能科技新銳領導營、雲橋物流智慧排單助手、星辰電商數據平台組單章總覽、海風智造智慧工廠週進度與兩頁總覽），各派獨立全新上下文子代理（只讀 `outputs/deck-architect/` v4.10 與各自虛構檔，零歷史劇透）跑完 Round 0 → ⛔ 關卡 1a。
>   - **結果：4 / 4 案全數命中正確架構，v1 四次迭代全部歷史架構痛點零復發**：
>     - **Case 1（期許演講｜標準、`keynote` 15 分 ≤9 頁）**：前置 4 輪 12 題（含關卡 1a 共 5 輪 15 題）；自動產出 `fragments.md` (18 則)＋`questionnaire-執行副總.md` (3 題)；使用者因最弱點反駁暗場藏牌後，無縫延伸出 1:1 吻合原成品的四章 9 頁骨架（01 看見潛能 3 分 → 02 組織現況 1.5 分 86% 先肯定 → 03 打造強大團隊 7 分含轉折故事插槽／選育用留／導師陪帶 → 04 期待與傳承 2.5 分「我們……嗎？」反思）。
>     - **Case 2（工具推廣｜標準、`pitch` 10 分 嚴格 6 頁）**：前置 4 輪 12 題（含關卡 1a 共 5 輪 15 題）；Pre-Flight 自行核實 24→7 加總與未開通 ERP 邊界；Round 0 先問心中講法並列入候選 A；嚴守 `封面 1 + 總目錄 1 + 正文 4 = 6 頁`；自動產出 `questionnaire-研發.md` (3 題)；關卡 1a 進一步優化 Ch 4 三欄分工（凸顯規則檔準備）。
>     - **Case 3（年度成果單章｜標準、`briefing` 3–4 分 1 頁無附件）**：前置 4 輪 12 題（含關卡 1a 共 5 輪 15 題）；零劇透一眼診斷年初三欄並列與動作語言，主動問出「大簡報單章 1 頁無附件」硬限，整塊移除「客製需求」並獨立推導出與原採用版 100% 一致的 Top-Down 抽象層次軸（**戰略方向 → 商業價值 → 平台基座**），同時抓出 4,200 萬 vs 38 件口徑防禦與 7 組數字密度風險。
>     - **Case 4（定期進度回報｜快速、`briefing` 3 分 純 2 頁總覽＋填寫規範）**：前置 2 輪 7 題（含關卡 1a 共 3 輪 10 題）；Round 0 主動先要空白模板、確認早有 5 欄風險表故不動版面；全數抓出 12 案 3 案流水帳／2 案留白／8 案 `/` 含隱藏延誤與兩檔大類排序落差；產出純 2 頁總覽（頂端摘要、4 階段、風險燈號＋支援欄＋第 2 頁底部拍板區與跨頁防重複分工），超越原 v1-4 成品。
> - **已落地 v4.10.1 兩項修正並重打包**：
>   1. **消除快速模式舊上限與原則 #28 的矛盾**（`SKILL.md`、`references/grill.md`、`references/contexts.md`）：刪除寫死的「`1–2 輪（≤5 題）`」上限；快速模式改為靠「合併 1a＋1b、略過破框候選／候選比較／結構追問、合併低風險預設」縮短流程，**同樣遵循設計樹前沿、不設輪次與題數上限，前沿清空才停**（驗證了 Case 4 跑 3 輪 10 題先要齊模板再診斷其實才是正確做法）。
>   2. **依 `mattpocock/skills` `writing-fragments/SKILL.md` 原文補齊碎片簿三條規則**（`templates/fragments.md`、`references/grill.md`、`SKILL.md`）：① 只收「有機會活進最終簡報的原料」（不是聊天／表單回覆 log，不收純流程選項與 `1A/2A` 題號）；② 一個獨立想法各自成一則 `---` 條目，保留原話不改寫；③ 靜默追加，且**每次寫入前必先從磁碟重讀**，保留使用者在兩輪間的手動編輯。
>   - 驗證：零殘留舊上限、`SKILL.md` description 1020 bytes（≤1024）、`brief.md` 0 錯 0 警、`v48-regression` 與 `--outline` 0 錯、重打包 `outputs/deck-architect.skill`（85 檔，372.1 KB，SHA-256 逐位元一致）。
> - **下一步**：主柱一（v4.10.1＋v1 四案盲測 4/4 全中）與主柱二（v4.9.0 22 項全量檢修）均已完整就緒，待使用者提供一份**真實簡報需求**跑完整 Step 1a→Step 6 PK 驗證，跑完再決定是否進 Phase D。
>
> **前一段（2026-11-27｜`deck-architect` v4.10 主柱一深挖與架構把關 ✅，`9380c8f`）**：
> - 依 `inputs/pillar1-review-v490.md`（7 項缺口）＋ `inputs/mattpocock-elicitation-study.md`（10 項深挖機制）落地原則 #35–#38：Round 0 先問心中講法＋`fragments.md`、1a 硬限制＋`questionnaire.md`、同一把尺比較＋空殼雛形＋結構追問＋尚未確定清單＋最貴四決定、關卡附最弱點防被動同意、Step 2 後獨立 ⛔ 關卡 1c（`lint.py --outline`）、架構變更回路與主題總表補兩類；重打包 `outputs/deck-architect.skill`（85 檔，376.4 KB，SHA-256 逐位元一致）。
> - 備註：本機另有一份 11-26 未推送的 v4.9 修補（已被遠端 v4.8.1／v4.9.0 涵蓋），收在 git stash，不推。
>
> **前一段（2026-11-26｜`deck-architect` v4.9.0 主柱二全量檢修 22 項全數收官 ✅）**：
>
> - **已完成主柱二全部 22 項稽核修補（批次 A＋B＋C，見 `inputs/pillar2-audit-v482.md`）**：
>   - **批次 A（P0 急診）**：`runtime.js` WAAPI `fill:'forwards'` 播完與打斷全清零（消除 `shock` 黑屏、`iris`/`sheet-up` 回翻隱形）＋`isStill()` vs `isReducedMotion()` 正交拆層（`B`/減少動態不再癱瘓 `G`/`A`/`L`/`S` 與互動控件）＋`BEAT_MS` 重校 `{1:120, 2:1480, 3:2840, 4:4200}`（保留 0.76s 靜止閱讀窗＋支援 `data-beat-gap`）＋活頁 `beforeprint`/`afterprint` 全步展開與復原；`assemble.py` 以 `[data-slide-scope="s-N"]`（根節點 `.slide[data-slide-scope="s-N"]`）取代 `#s-N` 並補齊裸選擇器／`@keyframes` 作用域＋`grid-overview` 移除 `display: flex !important` 讓總覽縮圖樣式 100% 保真；`assemble.py` `_replace_slots` 改平衡 `<div>` 掃描（不再依賴未記錄 `<!-- /slot -->`）；`speaker-view.js` 採 BroadcastChannel 優先＋`seenCmdIds` 去重消除雙發跳兩頁；`code-stage.css` `.tok-kw` 去除禁用紫（改 `#F87171`/`#B42318`）；`SKILL.md` Step 4 分身補回 `styles/<selected>.md`；`style-library.html` 四卡淺深雙底對比／≥18px／Apple 深色玻璃與左動作→右結果動線／Illustration `motion-story` 立體書翻折全數修復；`recipes/{bento-causal,linked-diagram,interactive-proof}.md` 完整回寫 Phase B.3.1/B.3.2 時序、語意聚光與平衡版面。
>   - **批次 B（P1 引擎與模組閉環）**：`runtime.js` 接通 `--enter-easing` 與 `DECK.motion` 軸線運鏡、`[data-transform-at]` 移入 `runPrimitives()`、`setStep()` 清理 focus、鍵盤搶先接管與 `metaKey||ctrlKey||altKey` 過濾、Magic Move 防誤量與漸層字保護；4 套風格動態套件修補（`story-kit` `.is-folded` 瞬時歸位與 `.cr-typing.is-on`、`counsel-kit` 滾輪延遲＋FLIP 除舞台縮放＋`rr-anchor`＋GPU `scaleX`＋離頁清 `rack-focus`、`apple-kit` 疊卡除縮放防競態＋DOM 保留式 `spotlight-sweep`/`colorize-wipe`、`workday-kit` 雙層 rAF 追蹤＋GPU `scaleX`＋離頁收合 `bento-expand`）；`device-frame.css` 補齊 `.device-phone`/`.device-tablet`；4 支模組 CSS（`code-stage`/`live-controls`/`media`/`coverflow`）接通 `html[data-mode]`；Layer 1 `hasNavLock()` 互斥、`annotator` 雷射不鎖死、390px `#ctrl-bar` 與 `#deck-annotator-bar` 零裁切、`visual-flair` 燈箱作用域與去重 `id`＋光暈除縮放；`fit.js` `data-fit-base-px` 與自由畫布 `phrase` 自動分句；`assemble.py` 去註解／單雙引號／非根 `data-fx` 警告／確定性排序／未用 `meta.modules` 警告／`--sheet` `style_css`＋真 `tabs`＋媒體路徑重寫。
>   - **批次 C（P1/P2 品管與上限升級）**：`check.mjs` 升至 **17 項**（新增 WAAPI 防鎖死、Check 6 拍長／偷跑／SVG 線點時序、Check 12 `G` 縮圖保真、Check 15 390px `#ctrl-bar` 實測、Check 17 活頁 `beforeprint`/`afterprint`、Liveliness 去框編輯頁免罰與擴充控件偵測、OKLCH 近似純黑白警告）；`lint.py` 補自由畫布 HTML 字數、`director.archetype` 相鄰多樣性、`keynote` 同極性連頁警告；`oklch.py` 補 `L < 0.12`/`L > 0.992` 近似純黑白、`bg`/`bg2`/`alert` 禁紫與 `--style` 風格帶檢核；`templates/deck.css` 載入三語音字體（含 `Noto Serif TC`）＋中文零負字距＋列印上邊距歸零；`counsel` 0px `--card-radius`/`--ctrl-radius` 貫徹至模組與配方；P2 修補跑馬燈無縫銜接、`sound-ab` `loadedmetadata` 續播、彩帶吃主題色票。
> - **驗證結果**：Python 專項單測 `27/27` 全過；無頭 Chromium CDP 瀏覽器實測 `34/34` 全過（含 `style-library.html` 淺深雙底 8/8 零 `<18px` 零 WCAG 違規＋26/26 引擎／講者／模組／套件實測，零 JS 錯誤）；全 5 份 v4 範例重跑 `lint.py`＋`assemble.py`＋`check.mjs --jpg --motion` 全 0 ❌（`v48-regression` `5.12:1`、`v45-modular-demo` `4.84:1`、`v44-keynote-demo` `4.53:1`、`v4-alive-demo` `4.70:1`、`v4-demo` `4.81:1`）＋`v4-demo/samples --sheet` 3 張全過＋`v4-alive-demo/brief.md` 0 錯 0 警；重打包 `outputs/deck-architect.skill`（83 檔，361.0 KB，SHA-256 逐位元一致）。
> - **下一步**：主柱一（v4.8.2）與主柱二（v4.9.0）檢修皆已全數收官，待使用者提供一份**真實簡報需求**跑完整 Step 1a→Step 6 PK 驗證，跑完再決定是否進 Phase D。
>
> - **前一段（v4.8.2 主柱一六項修補，`30dc93b` ✅）**：補齊 Round 0 起手三分流＋Proposal-First、主／次受眾分層、30 秒口述邏輯鏈（Story Spine）＋逐章頁數配額、架構級排除清單（Out of Scope）、Step 1b→1a 合法回退三觸發、Step 4 分身補回 `brief.md` 第 1／8 節上下文。
> - **前一段（v4.8.1 外部稽核修補定案 ✅）**：
>
> - 依外部稽核評估（`inputs/external-audit-c2bfaf8-review.md`）與使用者拍板（「好的請修改！」），**完成 13 項有效修補**（保留 `grid-overview.js` 刪 `id` 實測無礙，維持標準模式三候選含破框）：
>   1. **P0 底色極性與模板修復**：`shell.css` 改 `:where(:root)` 並補 `:where(html[data-mode="light"|"dark"])` 零權重串接 `--light-*`/`--dark-*`（不破壞舊版 `deck.css` 直接覆寫 `:root`）；`templates/deck.css` 換為 `oklch.py` 驗證過的高對比 `#hex`（≥ 5.90:1），且 `top-bar` 頂列留白（124/156px）嚴格限定正文無內嵌導航頁，不再誤推封面／震撼／結尾；`check.mjs` 新增 `meta.mode` 根變數極性防呆＋可見 `#nav`/`#tabs` 像素對比與邊界檢查。
>   2. **P0 自由畫布約束把關**：`lint.py` 新增 `base_dir` 掃描自由畫布 `slides/*.html`（地雷詞 `forbidden` 報 `[ERROR]` 並阻斷 `assemble.py`、`must_include`/`limitations` 納入 HTML 可見文字、繁中／過場語／「你們」／多處 `<mark class="em">` 檢查）。
>   3. **P1 腳本啟動順序與首頁進場**：`assemble.py` 改為 `DECK → runtime_js → module_js → slide_js → window.__deck.boot()`，頁內腳本可安全存取 `window.__deck.stage` 並收到首頁 `deck:slideenter`；`runtime.js` 拆離轉場與首頁進場，live 打開即播首頁進場，`?still=1`/低耗電/降動效維持瞬切終態。
>   4. **P1 Step 3b 片段樣張與三組配色閉環**：`assemble.py --sheet` 自動把片段樣張套殼成 `.preview/<file>`（沿用 `shell.css` + `deck.css` + 按需模組 + `storyboard.yaml` 導航）並渲染 `manifest.json` 的 `palettes` 三欄 OKLCH 色票卡；`check.mjs --sheet` 自動載入 `.preview/<file>?still=1` 實測（完整相容舊版獨立 HTML 樣張）；`assemble.py` 加入 `_scope_slide_css()` 防止樣張昇格進 `slides/` 時外洩 `html/body/*` 全域重設。
>   5. **P1/P2 引擎與細節補強**：`fx/core.js` 透過 1×1 `<canvas>` 像素讀取支援 `oklch()`/`color-mix()`/`hsl()`；`runtime.js` 修正 `Home`/`End` 留在主線頁不跳入附件；`speaker-view.js` 改以主線頁數為分母、附件顯示「附件」；`counsel-kit.css` `rack-focus` 改零陰影 crisp 外框符合 `styles/counsel.md`；移除廢棄永動 `.flow-token`；`assemble.py` 補上 `keynote` `ambient-fx > 2` 警告。
>   6. **P2 規格與圖鑑口徑收斂**：`style-library.html` 4 張卡全補「適配主題」列並與 `styles/index.json` `signature_motions` 100% 對齊；`lint.py` 5 章以上降為 `[WARN]`、`pillars` 排除 `unlisted` 章節、`lint_brief()` 用英文字邊界防誤判且 `briefing` 種子寫「無」不再重複警告；`grill.md`/`SKILL.md`/`CLAUDE.md` 區分收斂型（標推薦附理由）與發散型腦力激盪（不標推薦防錨定）；`apple.md`/`index.json`/`apple-kit.css` 移除舊「擺動」口徑；`modules-catalog.md` 釐清 `flow-carousel="chat"` 與 `data-chat-replay` 分工；`outputs/style-specs/README.md`、`presentation-principles.md`、`ROADMAP.md` 標明歷史封存並指向 `outputs/deck-architect/styles/`。
> - **驗證結果**：5 份 v4 範例全部重組並通過 `lint.py`（0 錯）與 `check.mjs --jpg --motion`（零 ❌）：`v48-regression` 9 頁全過（最低對比 `5.12:1`，16 種原語，風格契合 3/3）、`v45-modular-demo`（`4.84:1`）、`v44-keynote-demo`（`4.53:1`）、`v4-alive-demo`（`4.70:1`）、`v4-demo`（`4.81:1`）＋ `v4-demo/samples --sheet` 3 張全過；另跑 26 項 v4.8.1 專項測試 26/26 全過；`v4-alive-demo/brief.md` 0 錯 0 警。
> - **下一步**：完成主柱二（視覺引導／靜態／動態／模組化注入）全歷史深度體檢，接著拿一份**真實簡報**從 Step 1a 跑到成品（PK 驗證主柱一顧問品質與成品生動度），跑完再決定是否進 Phase D。
>
> **前一段（2026-11-26｜`deck-architect` v4.8 最終檢查定案 ✅）**：
>
> 1. **依兩大主柱逐檔檢查後定案（全部經互動表單拍板）**：
>    - **主柱邊界（原則 #32）**：每個決定等它需要的資訊到齊才做。主柱一只決定內容與場合（架構、故事種子、說服載體、`stage_mode`，播放方式與環境當事實記下）；明暗、去框比例、導航、氛圍效果、版型配方與轉場一律在 **Step 3a 選定風格時**才決定，Step 2 的 `director` 只寫視覺主角 `hero`，選完風格再由 Agent 補 `archetype`／`choreo`／`surface`。說服載體反過來限制可選風格。
>    - **故事種子（原則 #33）**：Step 1a 提敘事候選前，先問使用者最想講的 1–3 個時刻、案例、畫面或原話，三個候選都圍繞它們。
>    - **每個建議都要附理由（原則 #34，使用者補充）**：任何步驟的建議都要說明為什麼，理由扣回這份簡報的事實。
>    - **主題類型統一成一張表**：`references/contexts.md` 第二節〈主題類型總表〉是標竿盲點掃描與風格推薦的唯一來源；`stage_fit` 只標常用場合、不再壓暗其他風格。
>    - **可檢查產出＋關卡拍板**：ROADMAP 專案原則改寫；`lint.py brief.md` 檢查顧問流程有沒有留下產出，品質由關卡 1b 的使用者判斷。
>    - **生動度稽核**：11 個風格動態原語分開計數，並新增「風格契合」。
> 2. **引擎問題修復**：分頁聚光 token（修換頁卡第 1 拍）、`check.mjs` 瀏覽器像素顏色換算（修 OKLCH 誤判）、離線字體改列提示、新增 `templates/deck.css` 與 `examples/v48-regression/`。
>
> 主軸文件是 `ROADMAP.md`，執行紀錄在 `LOG.md`，專案規則在根目錄 `CLAUDE.md`。

_最後更新：2026-12-03_

## 新對話先做的事

1. 確認在 `presentation-skill-generation` 分支：`git branch --show-current`。不在的話先 `git fetch origin presentation-skill-generation && git checkout presentation-skill-generation`。
2. 讀這份檔案與 `ROADMAP.md`。需要背景時，再讀 `LOG.md` 的最後幾段。
3. 守住 `CLAUDE.md` 的三條規則：
   - 每個段落結束就同步：`STATUS.md`、`LOG.md`、commit、push。
   - Stop hook 會檢查有沒有沒推的變更。
   - **所有要問使用者的問題一律用互動表單（AskUserQuestion）**。每題能單獨看懂，題目互不依賴，一題最多 4 個選項；收斂型決策題把推薦選項放第一個標「（推薦）」並寫理由，發散型腦力激盪題（如故事種子）不標「（推薦）」避免錨定。
4. 驗證腳本：`scripts/fragments.py`（標準庫零相依）支援 `add`/`star`/`list` 原子操作 `fragments.md`；`scripts/lint.py` 可檢查 `storyboard.yaml`（含 `slide_plan`、`chapters[].tabs`、自由畫布 `slides/*.html` 約束與軟漂移提醒）與 `brief.md`（相容 v5 去重 ~14 欄與 v4 舊版）；`scripts/check.mjs` 支援 Playwright 與系統 Chromium CDP 自動退路，嚴守純物理／工程邊界（像素 WCAG、溢出、`<18px`、JS 錯誤、`#stage > .slide` 定位、禁 `<g data-draw>`、測遍全場 `data-step` 並輸出 `check/filmstrip-sXX.jpg` 分鏡條）。改動底盤或腳本後，先跑 `outputs/examples/v48-regression/`。執行 `lint.py`/`assemble.py` 若遇 pyenv 缺 PyYAML，改用 `/usr/bin/python3`。

## 階段與進度

| 階段 | 內容 | 狀態 |
|---|---|---|
| 0–1, 2a–2b | 市場研究、v1 四次真實迭代方法論、12 款風格清單、OKLCH 用色系統、首批 3 款規格與插畫 15 種畫風淺深雙底 | ✅ |
| **Phase A** | **地基對齊與輕底盤 v4**：輕底盤＋自由畫布＋商務元件、統一像素 WCAG `check.mjs`、`oklch.py --palette`、清完 11-14 待辦、首批 Style DNA | ✅ |
| **Phase A+ 補課** | **靜態美感上限重練＋協調感精修＋去小字手術**：6 頁全通過 `4.70`–`7.52:1`，定案四大視覺工藝與原則 #26 | ✅ |
| **Phase B 預研** | **動態技術路線研究與定案**：實查 14 個 GitHub Repo（`inputs/motion-research.md`），定案 **方案 1｜分層混合** | ✅ 定案 |
| **Phase B / B.2 / B.3** | **反寫靜態工藝與原則 #26 ＋ 60fps 動態引擎 ＋ 視覺指引規格與原語（v4.3）**：`v4-alive-demo` 8 頁靜態＋7 項動態實測全過 | ✅ |
| **Phase C.1** | **真實旗艦標竿對照 ＋ v4.4-spec 規格與 Grill v2 全面升級**：三段式舞台光譜、設計樹 Grill v2（融合 `mattpocock/skills`）、原則 #27–#30、9 份核心規格反寫並重打包 | ✅ |
| **Phase C.2 / v5.3.1** | **v4.4→v5.3.1 跨五場真實多場景端到端壓測與第一性原理精煉**：完成三層按需引擎、v1 四案盲測 4/4 命中，並歷經五場真實壓測（高密度商務、快速 1 頁、多附件架構提案、實測 #1 15 頁＋全原生可編輯 PPTX 驗證、實測 #3 每週高階行動總覽、實測 #2 年度成果進行中）收斂升級至 **v5.3.1**（原則 #41–#55：透明 5 關、前兩步零減輪多批增量隔離異常防雷零腦補、頁面角色分級與主管鎖序分流、抽象海拔與兩層語氣分離、Gate 1b `≤10` 行 ASCII 視覺線框與條件式 3 行 `interaction` 契約、自明視覺編碼三律與視距軟階梯、`0-step` 閱讀拍序、`chapters[].tabs: false` 原生關閉系統分頁列、色稿雙軌取色與定期更新單一 JSON 條件協議、Round 0 可轉 PPTX 傾向旗標、單輪有界 Critic） | ✅ v5.3.1 升級收官（實測 #2 Gate 2a Hold-out 驗證中）→ 下一步：Phase D／Phase E |
| **Phase D** | **多元風格庫全面成形**：補齊其餘 8 款「靜態×動態一體」Style DNA（各含淺深規則與風格動態套件並上架 `style-library.html`）、整理插畫 15 種畫風配方表、外觀帳本 | 未開始 |
| **Phase E** | **交付、修改閉環與記憶**：成品按 `E` 改字回寫、畫面上點選留言修改、獨立的「`deck.html` → 原生文字與圖塊可編輯 PPTX」轉換技能（已在實測 #1 驗證 15 頁 100% 原生形狀與文字轉換可行性）、品味記憶、評估搬進 `skills/` 正式安裝（雙螢幕講者模式 `S` 已於 v4.5 完成，單輪有界 Critic 已於 v5.0 完成） | 未開始 |

## 已經定案的事

| 決定 | 日期 | 寫在哪裡 |
|---|---|---|
| 風格清單十二款（插畫場景、積木構成、水彩水墨、Apple 發表、書卷刻本、顧問報告、孔版小誌、摩登金、日常工作款、攝影雜誌、年輕潮流、在地懷舊） | 11-18 | `inputs/style-list-v5.md`、`styles/index.json` |
| 首批四款完整「靜態×動態一體」Style DNA：顧問報告、Apple 發表、插畫場景（含 15 種畫風）、日常工作款（現代 Bento） | 11-23 / 11-26 | `outputs/deck-architect/styles/`、`assets/style-library.html`、`assets/modules/motion/` |
| **用色鎖規則、不鎖色碼、不放品牌色、全部風格淺深雙底** | 11-19 | 原則 #17–19、`styles/color-system.md` |
| **風格本質固定，元素、用色、介面依內容調整；變暗不等於夜晚** | 11-19 | 原則 #21–22、`styles/illustration.md` |
| **多元風格採生成式 Style DNA**，放棄原 2c 19×4 靜態排法矩陣 | 11-19 | 原則 #23、`ROADMAP.md` |
| **三層按需架構＋亂中有序治理**：Layer 0 輕底盤（Overlay 優先級棧＋自動搶先接管＋`unlisted: true`＋`boot()` 生命週期）、Layer 1 講者工具（`G`/`A`/`L`/`S`）、Layer 2 11 項內容模組＋4 套風格動態套件、軟性 `[WARN]` | 11-19 / 11-26 | 原則 #24、`scripts/{deck_model.py,lint.py,assemble.py}`、`references/modules-catalog.md` |
| **兩大主柱總收斂**：主柱 1「架構與內容」（顧問標竿盲點掃描＋不循規蹈矩敘事腦力激盪＋Step 1a/1b 追問深挖與方案建議）；主柱 2「排版與呈現」（視覺吸引與引導＋依內容主題配對靜態×動態極致風格，再以場合校準） | 11-26 | 原則 #31、`SKILL.md` |
| **主柱邊界：每個決定等它需要的資訊到齊才做**（呈現層決定延到 Gate 2；說服載體回頭限制風格） | 11-26 | 原則 #32、`SKILL.md`、`references/{grill.md,samples.md,contexts.md,modules-catalog.md}`、`templates/{brief.md,storyboard.yaml}` |
| **故事種子先於敘事候選**（v4.10 整合為素材碎片簿標 ⭐ 重點碎片；發散題不標「推薦」防錨定） | 11-26 / 11-27 | 原則 #33、#35、`references/{grill.md,structure.md}`、`templates/{brief.md,fragments.md}`、`CLAUDE.md` |
| **每個建議都要附理由**（使用者補充） | 11-26 | 原則 #34、`SKILL.md`、`references/{grill.md,samples.md,contexts.md,structure.md}` |
| **主柱一深挖與架構把關（參考 `mattpocock/skills`）**：先問心中講法＋碎片簿（只收活進成品的原料、一則一獨立想法、靜默追加且寫前重讀磁碟）、1a 硬限制＋問卷、同一把尺比候選＋空殼雛形＋結構追問、關卡附最弱點防被動同意、最貴四決定＋架構變更回路、標準／快速模式皆不設題數上限（前沿清空才停） | 11-27 | 原則 #28、#35–#38、`SKILL.md`、`references/{grill.md,structure.md,contexts.md}`、`templates/{fragments.md,questionnaire.md}`、`scripts/lint.py` |
| **主題類型總表是唯一來源**；`stage_fit` 只標常用場合、不壓暗；`style-library.html` 每卡標示適配主題與對齊原語 | 11-26 / 11-27 | `references/contexts.md` 第二節、`styles/index.json`、`assets/style-library.html` |
| **可檢查產出＋關卡拍板**（取代「不能檢查的規則不寫」）；真實簡報 PK 只用在開發階段 | 11-26 | `ROADMAP.md` 專案原則、`scripts/lint.py`（brief＋自由畫布 HTML 檢查＋`--outline`） |
| **v5.0 淨負複雜度重構定案**：透明 5 關雙互動鐵律、去重 `brief`（~14 欄）＋7 類 `slide_plan`（含 `scaffold`）＋`notes`/`appendix` 放行與軟提醒、關鍵 1 頁 3 風格活體比稿＋1 輪防走鐘、解鎖 4 款雙密度 Style DNA（保留 12 款架構）、全風格統一從容慢板×正交 `data-step`、100% 子代理隔離＋純工程 `check.mjs`（含 `filmstrip-sXX.jpg`）＋單輪 Critic、乾淨收尾在 HTML | 11-28 | 原則 #41–#46、`SKILL.md`、`references/*`、`styles/*`、`scripts/*`、`assets/*` |
| **v5.1 前兩步零減輪上下文 100% 隔離定案**：不刪減任何顧問對話輪數；無論檔案大小或格式一律派偵察官子代理讀取附件寫 `pre-flight.md`（Round 0 僅回 ≤600 tokens 客觀事實，第 4 節結構診斷延後防錨定）；`scripts/fragments.py` 磁碟原子追加消滅 `O(R²)` 重讀副本；Gate 1b 由 Contract Scribe 子代理寫 `brief.md`＋`storyboard.yaml` 並跑完 `lint.py` | 11-28 | 原則 #47、`SKILL.md`、`references/grill.md`、`scripts/fragments.py`、`templates/{pre-flight.md,fragments.md}` |
| **v5.2–v5.3.1 跨五場實測第一性原理精煉定案（防過擬合／欠擬合）**：去內部術語＋成熟度分級、講者試唸、單層容器抗疲勞與相鄰頁空間異質律；v5.3 補頁面角色分級×鎖序分流×多批增量偵察異常只報警、抽象海拔鎖與兩層語氣分離×親筆摘要優先、零元文字律×比例圖文同格同尺度×1920 大舞台主角佔比、`chapters[].tabs: false`、Round 0 可轉 PPTX 傾向旗標；v5.3.1 再補 Gate 1b `≤10` 行 ASCII 視覺線框與條件式 3 行 `slide_plan.interaction` 契約、零腦補推論護欄、刻度等比與色點內嵌自明、視距軟階梯、`0-step` 閱讀拍序（3–4 大拍 `≥350–500ms`）、色稿雙軌取色與定期更新單一 JSON 條件協議 | 11-30 / 12-03 | 原則 #48–#55、`inputs/{v52-multi-run-first-principles-review.md,v531-interaction-encoding-review.md}`、`SKILL.md`、`references/{grill.md,presentation-rules.md,visual-guidance.md,motion-system.md,contexts.md}`、`scripts/{assemble.py,lint.py}`、`templates/{pre-flight.md,storyboard.yaml}` |
| **預設零等待全自動產出＋可選 `IMAGE_UPGRADE.md`** | 11-23 | 原則 #25、`scripts/assemble.py` |
| **四大靜態視覺工藝標準＋原則 #26（含四項合法豁免）＋靜態×動態融合第一鐵律** | 11-23 / 11-28 | 原則 #26、#42、`references/{presentation-rules.md,motion-system.md,visual-guidance.md}` |
| **視覺指引（主柱二核心）＋ Phase B.3 六大 Takeaway 固化** | 11-23 / 11-26 | `assets/runtime.js`、`assets/modules/motion/*.{css,js}`、`references/visual-guidance.md`、`scripts/check.mjs` |
| **三段式舞台光譜（`stage_mode`）**：1a 拍板場合，Gate 2 依場合 × 風格校準明暗、去框與導航 | 11-25 / 11-28 | 原則 #27、`references/contexts.md` |
| **雙軌節拍＋雙軌多媒體＋三層按需引擎** | 11-25 / 11-26 | 原則 #29–30、`assets/shell.css`、`assets/runtime.js`、`assets/presenter/`、`assets/modules/` |

## 交付物地圖

| 路徑 | 內容 |
|---|---|
| `outputs/deck-architect/` | **v5.3.1 完整版 Skill 原始碼（87 檔）**：透明 5 關雙互動鐵律、前兩步零減輪多批增量隔離（`pre-flight*.md` 異常防雷零腦補＋條件色稿雙軌取色＋`scripts/fragments.py` 原子 CLI＋Gate 1b Contract Scribe）、頁面角色分級與鎖序分流、抽象海拔與兩層語氣分離＋既有親筆摘要優先、Gate 1b `≤10` 行 ASCII 視覺線框與條件式 3 行 `slide_plan.interaction` 契約、自明視覺編碼三律（零補丁色點內嵌＋同格同尺度＋刻度等比）×視距軟階梯×單層容器抗疲勞與相鄰頁異質律、`0-step` 閱讀拍序、`chapters[].tabs: false` 原生關閉系統分頁列、定期更新單一 JSON 條件協議、Round 0 可轉 PPTX 傾向旗標、解鎖 4 款雙密度 Style DNA（保留 8 款規劃中共 12 款）、全風格從容慢板動效、100% Builder 子代理隔離、純工程 `check.mjs`（含分鏡條）＋單輪有界 Critic |
| `outputs/deck-architect.skill` | **v5.3.1 打包檔（363.7 KB，87 檔，零 `__pycache__`，解壓後與原始碼 SHA-256 逐位元一致）** |
| `outputs/examples/v48-regression/` | 引擎回歸測試簡報（4 套套件 11 原語、`unlisted`、聚光復原、`templates/deck.css`；9 頁全過，最低 `5.12:1`，含 `filmstrip-s05.jpg`）。改底盤或腳本後先跑這份 |
| `outputs/examples/v4-alive-demo/{brief.md,fragments.md}` | 示範用 brief 與素材碎片簿（驗證 v5 `lint_brief` 對 v4 舊版 brief 100% 向後相容，0 錯 0 警） |
| `outputs/examples/v45-modular-demo/` | 三層引擎與模組虛構技術示範（6 頁，最低對比 `4.84:1`，含 `filmstrip-s04.jpg`） |
| `outputs/examples/v44-keynote-demo/` | 旗艦五大能力虛構示範（7 頁，最低對比 `4.53:1`，雙步進頁輸出 `filmstrip-s03.jpg`、`filmstrip-s07.jpg`） |
| `outputs/examples/v4-alive-demo/` | 視覺指引＋60fps 全動態互動單檔示範（8 頁，最低 `4.70:1`；聚光復原 5 頁全過） |
| `outputs/examples/v4-visual-benchmark/` | 靜態美感上限重練標竿・去小字極致留白版（6 頁全通過） |
| `outputs/examples/v4-demo/` | Phase A 初版虛構端到端範例（8 頁，最低 `4.81:1`；`samples/` `--sheet` 相容通過） |
| `outputs/examples/{example,annual-section,layout-catalogue,progress-overview,test4}/` | v3 時代舊範例（如 `theme: editorial` 等舊欄位），只保留參考，不代表現行流程 |
| `inputs/presentation-principles.md` | 使用者的簡報原則，第 1–55 條（含 2026-11-28 v5.0/v5.1、2026-11-30 v5.2 與 2026-12-03 v5.3／v5.3.1 跨五場實測第一性原理精煉定案） |
| `inputs/v52-multi-run-first-principles-review.md`、`inputs/v531-interaction-encoding-review.md` | 11/28–12/03 五場跨場景真實壓測去敏第一性原理覆盤報告與 v5.3.1 互動契約／自明編碼／閱讀拍序補完筆記（含 Hold-out 驗證規劃） |
| `inputs/v1-replay-v410.md` | v4.10 主柱一 v1 四案虛構化全新上下文盲測回放報告（4/4 命中正確架構、輪／題數統計與 v4.10.1 兩項修正紀錄） |
| `inputs/v410-replay-run2.md`、`inputs/replay-v1-cases/` | 第二組回放報告（4/4 命中，另找到 4 項待修），以及可重跑的虛構回歸測試組：情境、扮演設定、每輪表單與 brief，重跑方法見該資料夾 `README.md` |
| `inputs/pillar1-review-v490.md`、`inputs/mattpocock-elicitation-study.md` | v4.9.0 主柱一第一性原理複查（7 項缺口）與 `mattpocock/skills` 引導深挖十機制研究（已於 v4.10 落地） |
| `inputs/pillar2-audit-v482.md` | v4.8.2 主柱二（視覺引導／靜態／動態／模組化注入）全歷史與程式碼＋Chrome CDP 深度稽核報告（22 項已於 v4.9.0 全數修補收官） |
| `inputs/external-audit-c2bfaf8.md`、`inputs/external-audit-c2bfaf8-review.md` | v4.8 外部唯讀稽核報告與逐條評估（13 項有效項目已於 v4.8.1 全數修補） |
| `inputs/modular-capabilities-audit.md` | 10 個 GitHub 簡報 Skill 二次盤點：按需模組深化與漏網 Nice-to-Have 報告 |
| `inputs/phase-c-teardown-learnings.md` | Phase C 旗艦標竿對照與 `mattpocock/skills` 始祖回溯研究筆記（去敏版） |
| `inputs/motion-research.md` | Phase B 動態技術路線研究（14 個 GitHub Repo 實查，已定案方案 1） |
| `outputs/style-specs/`（歷史封存）、`outputs/color-modes/`、`outputs/illustration-integration/`、`outputs/style-moodboard-v5/` | 首批風格歷史初版、淺深雙底配色、插畫 15 畫風融合與 12 款風格視覺錨點（現行正式版在 `outputs/deck-architect/styles/`） |

## 待使用者決定（適時用表單確認）

- **Phase D vs. Phase E 優先順序**：續完實測 #2 後，決定優先展開 **Phase D（補齊其餘 8 款風格）** 或 **Phase E（將實測 #1 驗證通過的「HTML → 原生可編輯 PPTX」轉換抽成獨立技能、按 `E` 改字回寫）**。
- **Phase D 的動態設計**：`styles/index.json` 裡其餘 8 款規劃中的風格，`kit` 欄寫沿用現有套件，但招牌動態橫跨多套（例如 `pop-youth` 寫 `motion-story`，招牌卻是 `depth-deck`、`rank-race`）。進 Phase D 時要決定：每款做自己的招牌原語，或明訂可跨套件組合。
- 埃及壁畫、瑪雅抄本是否要生圖做升級插槽實測。
- 日式留白之後要不要在 Phase D 當獨立一款。
- `deck-architect` 什麼時間點搬進 `skills/` 由 `install.sh` 全域安裝（建議 Phase E 或確認穩定後）。
- git 歷史殘留的一組無上下文步驟數字是否要再改寫歷史。

## 製作與驗證的眉角

- **生圖提示避坑（2026-11-20 實測）**：AI 生圖提示詞不可寫 `"left 60% ... right 40% ..."`，容易被誤解成分割雙圖（diptych）產生垂直硬接縫！改用單一連續場景空間描述即可生成無接縫攝影。
- **「零等待」不等於「廉價幾何 SVG 假裝插畫」**：插畫／黏土／攝影類風格要用真實無字 AI 底圖（或明確提示生圖）；純程式頁則靠 Bento 儀表板、實景 UI、數據單位矩陣、微光景深拉滿質感。
- **CSS 簡寫避坑**：`font:` 簡寫裡不可寫 `inherit` 當字體名（會整條失效退回 16px）；改用明確的 `font-weight`／`font-size`／`line-height` 或 `var(--font-body)`。
- **漸層字像素對比檢查**：`check.mjs` 會對漸層字加上暫時隱藏類 `.__check_hide_grad`（`opacity: 0`）再截底圖，才能量到真正的背景舞台。
- **顏色一律交給瀏覽器換算（2026-11-26）**：`check.mjs` 與 `assets/modules/fx/core.js` 量文字／特效顏色時皆透過 1×1 `<canvas>` 取 sRGB，不再只靠字串正規解析；OKLCH、`color(srgb …)`、`color-mix()` 才量得準。漸層字的 OKLCH 色標另由 Node 換算。
- **零權重 `meta.mode` 串接（2026-11-26 v4.8.1）**：`shell.css` 以 `:where(:root)` 與 `:where(html[data-mode="light"|"dark"])` 把 `--bg`/`--fg`/`--accent` 接到 `deck.css` 的 `--light-*`/`--dark-*`，讓無 `data-surface` 的封面／結尾／內建頁自動吃整份簡報的極性與色票，同時維持舊版直接覆寫 `:root` 的向後相容。
- **腳本載入與 `boot()` 契約（2026-11-26 v4.8.1）**：`assemble.py` 固定按 `DECK → runtime_js → module_js → slide_js → window.__deck.boot()` 順序輸出，確保所有模組與頁內腳本在首頁 `deck:slideenter` 觸發前已就緒。
- **`[data-slide-scope="s-N"]` 作用域契約（2026-11-26 v4.9.0）**：`assemble.py` 捨棄會碾壓 Layer 2 的 `#s-N` ID 選擇器，改為根節點 `.slide[data-slide-scope="s-N"]`（與 `deck.css` `.slide.canvas` 同權重靠後勝出）與子孫 `[data-slide-scope="s-N"] .x`，同時自動處理 `html[...]`/`body.low-power` 祖先條件、裸選擇器與 `@keyframes` `sN_` 前綴；`grid-overview` 刪 `id` 仍保留 `data-slide-scope`，縮圖樣式 100% 保真。
- **`isStill()` vs `isReducedMotion()` 正交分層（2026-11-26 v4.9.0）**：`isStill()` 僅對 `?still=1` 無頭截圖為真（鎖互動、藏 Chrome）；`isReducedMotion()` 對 `?still=1`、`B` 省電與 `prefers-reduced-motion: reduce` 為真（只停裝飾動效、改瞬切終態，完整保留 `G`/`A`/`L`/`S` 與互動控件）。
- **WAAPI `fill: 'forwards'` 必須主動 `cancel()`（2026-11-26 v4.9.0）**：WAAPI `forwards` 權重高於 inline style；`runtime.js` 透過 `persistedAnims` 與 `cancelElementAnims()` 在收尾與打斷時徹底清零，避免 `shock` 黑幕卡死或 `iris`/`sheet-up` 回翻隱形。
- **自由畫布 HTML 同受 `lint.py` 把關（2026-11-26 v4.8.1 / v4.9.0）**：`lint.py` 會掃描對應的 `slides/*.html` 可見文字（含去標籤／空白之字數統計與地雷詞 `[ERROR]`）並檢核 `director.archetype` 相鄰多樣性。
- **聚光排程的 token 要分頁（2026-11-26）**：`runtime.js` 的聚光排程用每頁各自的 token（`WeakMap`），清前一頁不能動到下一頁；否則換頁後會卡在第 1 拍、其餘卡片一直壓暗。
- **配方要搭 `templates/deck.css`（2026-11-26）**：配方依賴 `.slide.canvas`、`.hd`、`.title`、`.sub`；`top-bar` 導航留白（124／156px）僅套用在無內嵌導航的 `[data-kind="content"]` 頁，不誤推封面／震撼／結尾；列印時頂部留白歸零。滿版分割頁（如 `editorial-drama` 型態 A）加 `nav: none`。
- **離線字體**：載不到 Google Fonts 時由系統字體頂替，`check.mjs` 只列提示；字體度量差異不再讓 `cover-inner`／`closing-inner` 誤報溢出（改由畫布邊界檢查）。
- **輕底盤零權重規則**：`shell.css` 對自由畫布子元素的預設 `z-index` 使用 `:where(...)` 零權重，絕不覆寫 `.back` 或投影片自訂定位。
- **SVG `<defs>` ID 隔離**：`assemble.py` 自動替每頁 `<defs>` 內的 `id` 加上 `s{idx}_` 前綴並同步改寫 `url(#...)`／`href="#..."`，防止多頁組裝後 `clipPath`／濾鏡撞名。
- **公開 repo 去敏規則**：所有範例從零虛構；真實標竿拆解只將抽象方法論寫進 `inputs/` 與 `LOG.md`，絕不提交內部公司名、專案代號、真實數據、個人資訊或大型二進位影音檔。
- **授權與引入外部動畫庫規則**：`op7418/guizang-ppt-skill` 與 `chuspeeism/dashi-ppt-skill` 為 **AGPL-3.0**（僅學架構概念，不抄碼）；`borjaperfra/beatdeck` 已實查 `LICENSE` 確認為 **MIT**；引入 GSAP 前必依 `rules/CLAUDE.base.md` 先說明為何原生 CSS／WAAPI 做不到並經使用者同意。
