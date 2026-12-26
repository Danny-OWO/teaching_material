# C++ 學習路線 Roadmap

從熟悉的起點往下讀。學會條件判斷和迴圈後，可以往 APCS 與競程前進，也可以用 Python 做專題。點選圖中的章節或題庫，就能直接開始練習。

<nav class="learning-map" aria-label="程式設計學習路線圖">
  <div class="map-start">
    <div>
      <small>國小・國中</small>
      <b>積木程式設計</b>
      <span>Code.org 或 Scratch</span>
      <span>用 CodeMonkey 銜接文字程式</span>
    </div>
    <a href="#level-0">
      <small>國中・高中　／　Level 0</small>
      <b>電腦如何執行程式</b>
      <span>認識原始碼、編譯與執行</span>
      <span>讀懂錯誤訊息，練習除錯</span>
    </a>
  </div>
  <div class="map-join"></div>
  <div class="map-core">
    <small>共同基礎　／　Level 1</small>
    <a href="#level-1"><b>變數、輸入輸出、判斷與迴圈</b></a>
    <span>選一種語言練習，試著寫出猜數字遊戲。</span>
    <div><a href="../snakify/">C++ · Snakify</a>　或　<a href="../ITS%20Python/ch01_exam_map_and_python_basics/">Python · 語法入門</a></div>
  </div>
  <div class="map-join map-split"></div>
  <div class="map-paths">
    <section>
      <b>APCS 與競賽程式設計</b>
      <div class="map-step">
        <a href="#level-1">基礎語法</a><a href="#check-1">APCS 初級</a>
        <span>追蹤變數，預測迴圈的輸出</span>
      </div>
      <div class="map-step">
        <a href="#level-2">解題實作</a><a href="#check-2">APCS 中級</a>
        <span>字串、二維 vector、格子模擬</span>
      </div>
      <div class="map-step">
        <a href="#level-3">基礎演算法</a><a href="#check-3">APCS 中高級</a>
        <span>排序、二分搜尋、前綴和、貪心法</span>
      </div>
      <div class="map-step">
        <a href="#level-4">資料結構與演算法</a><a href="#check-4">APCS 高級</a>
        <span>堆積、圖論、最短路徑、動態規劃</span>
      </div>
      <div class="map-step">
        <a href="#level-5">競程專題</a>
        <span>從 <a href="../AtCoder/">AtCoder</a> 或 <a href="../CSES_problem_set/">CSES</a> 卡住的題目選方向</span>
        <div class="map-tracks">
          <a href="#track-a">A　資料結構</a>
          <a href="#track-b">B　圖論</a>
          <a href="#track-c">C　動態規劃</a>
          <a href="#track-d">D　演算法</a>
          <a href="#track-e">E　競程數學</a>
          <a href="#track-f">F　字串</a>
        </div>
      </div>
    </section>
    <section>
      <b>Python 證照與專題</b>
      <div class="map-step">
        <a href="../ITS%20Python/">ITS Python</a>
        <span>讀程式、判斷輸出、找出錯誤</span>
      </div>
      <div class="map-step">
        <a href="../TQC%20python/">TQC Python</a>
        <span>依題意寫出函式，處理串列與檔案</span>
      </div>
      <div class="map-step">
        <b>選做專題・成績分析器</b>
        <span>讀取全班成績，計算各科平均，再把需要補考的名單輸出成檔案。</span>
        <span>假設缺考不列入平均，未滿 60 分要補考。輸入小安 80 分、小晴 50 分、小宇缺考，結果應為平均 65 分，補考名單只有小晴。</span>
      </div>
      <div class="map-step">
        <b>測試與改進</b>
        <span>如果全班都缺考，讓程式顯示「無有效成績」，避免除以零。</span>
        <span><a href="../ITS%20Python/ch07_file_io_and_filesystem/">檔案讀寫</a>　·　<a href="../ITS%20Python/ch08_debugging_exceptions_and_unit_tests/">除錯與單元測試</a></span>
      </div>
    </section>
  </div>
</nav>

**第一次寫程式**可以從 [Chapter 00](#level-0) 開始。**已經會寫迴圈**可以試做 [Level 1 的驗收題](#check-1)。**能獨立完成矩陣模擬**可以從 [Level 3](#level-3) 開始。

[入門](#level-0) · [基礎語法](#level-1) · [解題能力](#level-2) · [基礎演算法](#level-3) · [演算法與資料結構](#level-4) · [競程專題](#level-5) · [C++ 選修](#optional)

APCS 級別用來安排練習進度。想核對各級範圍，可以參考 [APCS 考試內容](APCS/APCS考試內容.md)與[歷屆題目整理](APCS/APCS題目彙整.md)。

## Level 0　Getting Started {#level-0}

目標是自己寫出、編譯、執行並提交第一支程式。

### 00　認識程式設計

- A01 程式語言與電腦如何執行程式
- A02 編輯器、編譯器與環境建置
- A03 C++ 程式架構與 Hello World
- O01 註解、縮排與命名

[Snakify 第 1 章](snakify/ch1_ch.md)

### 01　你的第一支程式

- B02 變數與常數
- B03 資料型別
- B01 用 `cin` 和 `cout` 讀寫資料
- B04 四則運算、整數除法與餘數

試著讀入總秒數，輸出幾分幾秒。用 0、59、60、125 檢查結果。

### 02　Online Judge

- A04 使用線上評測系統
- A07 讀懂題目、範例與輸出要求
- O02 處理不同輸入格式
- A05 認識 AC、WA、RE、TLE、MLE、CE
- A06 除錯與設計測試資料
- G02 手動追蹤變數的值

到 [Butterfly Judger](https://danny-owo.github.io/butterfly_judger/) 練習加法、交換數值與時間換算。確認程式只輸出題目要求的內容。

## Level 1　Programming Fundamentals {#level-1}

目標是獨立解出基礎數學、判斷與迴圈題。

### 03　數字與運算子

- B05 型別轉換
- B06 浮點數、精度與格式化輸出
- B07 溢位與下溢
- B08 賦值、遞增與遞減
- B10 運算子優先順序
- B13 `cmath` 常用數學函式

[Snakify 第 2 章](snakify/ch2_ch.md)

### 04　條件判斷

- B09 比較與邏輯運算
- O03 短路求值
- C01 `if`、`else if`、`else`
- C02 巢狀判斷
- C03 `switch` 與三元運算子

[Snakify 第 3 章](snakify/ch3_ch.md)

### 05　for 迴圈

- C04 計次迴圈
- C08 累加、計數、最大值與最小值
- C09 狀態更新與旗標
- A08 用虛擬碼表達解題步驟
- O05 檢查迴圈多跑或少跑一次的錯誤

[Snakify 第 4 章](snakify/ch4_ch.md)

### 06　while 迴圈

- C05 `while` 與 `do while`
- C07 `break` 與 `continue`
- C10 檔案結尾、終止值與多筆測資
- O04 找出無窮迴圈的原因

[Snakify 第 6 章](snakify/ch6_ch.md)

### 07　巢狀迴圈

- C06 巢狀迴圈
- G07 枚舉與暴力解
- G08 觀察規律

練習列出所有符合條件的數對，再用雞兔同籠驗證每組候選答案。

### 08　基礎數學

- L01 整除、因數與倍數
- L03 質數判定
- L02 最大公因數、最小公倍數與輾轉相除法
- L13 數列基礎
- O06 負數取餘數

### 09　進位制與位元運算

- B11 二、八、十六進位轉換
- B12 位元邏輯與位移運算

### 10　基礎解題

- G01 拆解題目並建立模型
- G03 找出邊界與特殊情況
- G04 將規則寫成程式
- G05 模擬狀態變化
- G13 構造反例

### Checkpoint 01　APCS 初級 {#check-1}

試做[初級練習題](APCS/APCS題目彙整.md)。不看解答寫出一題計數或流程模擬，手算一組邊界測資，並說明迴圈何時停止。

N01 C++ 基礎語法驗收 · N04 APCS 初級 · N03 基礎程式識讀 · N08 ZeroJudge 混合練習

## Level 2　Problem Solving {#level-2}

目標是處理序列、文字、矩陣，以及需要連續更新狀態的模擬題。

### 11　字元與字串

- B14 ASCII 與字元
- D05 `string`
- D03 索引、走訪與越界
- D06 `getline`、空白與換行

[Snakify 第 5 章](snakify/ch5_ch.md)

### 12　字串操作

- D07 搜尋、切割、插入與刪除
- D08 字串與數字互轉
- O07 用 `stringstream` 拆解一行輸入
- M01 回文判定
- M02 直接比對字串

### 13　Vector

- D02 建立與修改 `vector`
- D04 範圍式 for 迴圈
- F16 `auto` 基礎
- H01 線性搜尋
- D13 相鄰元素與連續區段
- O05 檢查頭尾索引

[Snakify 第 7 章](snakify/ch7_ch.md)

### 14　陣列與次數統計

- D01 傳統陣列
- D12 次數陣列
- H05 計數排序

### 15　函式

- E01 函式的宣告、定義與呼叫
- E02 參數與回傳值
- E03 區域變數、全域變數與作用域
- E04 傳值
- E05 傳參考
- E06 常數參考

[Snakify 第 8 章](snakify/ch8_ch.md)先讀函式與參考。遞迴留到第 23 章，想了解記憶體可以轉到 [C++ 選修](#optional)。

### 16　二維 Vector

- D09 二維陣列與二維 `vector`
- D10 逐列、逐行走訪矩陣
- D11 矩陣旋轉與翻轉

[Snakify 第 9 章](snakify/ch9_ch.md)

### 17　格子模擬

- G06 方向陣列與座標移動
- G05 多步驟模擬
- O09 分開保存新舊狀態
- G03 檢查四角、邊界與非正方形矩陣

練習 [b965 矩陣轉換](https://zerojudge.tw/ShowProblem?problemid=b965)。先手算一個 2 × 3 矩陣旋轉後的尺寸與索引，再用函式實作。

### 18　複雜度入門

- G09 時間複雜度
- G10 空間複雜度
- G11 從輸入限制估算可行做法
- O10 攤銷複雜度初探

### 19　STL 入門

- F04 迭代器與半開區間
- F07 `sort`、`reverse`、`find`、`min_element`、`max_element`
- F01 `pair` 與 `tuple`
- F16 結構化綁定

### 20　Set 與 Map

- F08 `set` 與 `multiset`
- F09 `map` 與 `multimap`
- F10 `unordered_set` 與 `unordered_map`
- O11 比較各容器的查找、插入與刪除成本

[Snakify 第 10 章](snakify/ch10_ch.md) · [第 11 章](snakify/ch11_ch.md)

### 21　綜合實作

- G01 從題目決定需要保存的資料
- G04 將較長的題目拆成數個函式
- G05 模擬多次操作與狀態更新
- G02 逐步核對中間結果

### Checkpoint 02　APCS 中級 {#check-2}

從[中級題庫](APCS/APCS題目彙整.md)各挑一題字串與矩陣模擬。能從空白檔案寫完、自行設計測資，並說明如何避免覆寫還要使用的資料，就可以進入下一階段。

N02 Snakify 綜合驗收 · N05 APCS 中級 · N03 中級程式識讀 · N08 ZeroJudge · N09 CSES Introductory Problems 選題 · N11 AtCoder ABC A、B 題

## Level 3　Fundamental Algorithms {#level-3}

目標是根據資料範圍選擇演算法，並解釋做法為什麼正確。

### 22　排序

- H02 氣泡、選擇與插入排序
- F02 用 `struct` 整理多欄位資料
- F06 自訂比較函式
- F05 Lambda 表達式
- O12 穩定排序

### 23　遞迴思維

- E08 遞迴與終止條件
- E09 呼叫堆疊
- L13 數學歸納法
- G12 正確性與不變量

[遞迴教材](APCS/recursion.md)

### 24　分治法

- H17 將問題拆成子問題並合併結果
- H03 合併排序
- H04 快速排序

### 25　二分搜尋

- H06 二分搜尋
- H07 `lower_bound` 與 `upper_bound`
- G12 用迴圈不變量檢查搜尋區間

[二分搜尋](APCS/binary_search.md) · [不要把 Sam 留在被撕掉的那一半](APCS/binary_search_protocol_v1.1.md)

### 26　前綴和

- H09 [一維前綴和](APCS/1d_prefix_sum.md)
- H10 [二維前綴和](APCS/二維前綴和.md)

### 27　差分

- H11 [一維差分](APCS/1d_difference_array.md)
- H12 [二維差分](APCS/二維差分.md)

### 28　雙指標

- H13 Two Pointers
- H14 Sliding Window 滑動視窗

### 29　堆疊與佇列

- F11 `stack`、F12 `queue`、F13 `deque`
- I02 堆疊實作與應用
- I03 佇列實作與應用
- I04 雙端佇列

[Stack 與 Queue 教材](APCS/stack_and_queue.md)

### 30　進階枚舉

- L08 排列與組合
- H19 列舉排列與組合
- H18 回溯法
- O13 剪枝
- H20 位元遮罩枚舉

### 31　格子上的 DFS 與 BFS

- J03 深度優先搜尋
- J04 廣度優先搜尋
- J05 Flood Fill 區域填色
- J06 連通區塊
- O14 還原移動路徑

從第 17 章的方向陣列出發，先數島嶼，再找迷宮中最少的移動步數。試著說明為什麼每一步成本相同時，可以用 BFS 找最短路徑。

[DFS 教材](APCS/dfs.md)

### 32　樹

- I09 樹的基本概念
- I10 二元樹
- I12 樹的走訪
- I11 [二元搜尋樹](APCS/二元搜尋樹.md)

### 33　貪心法

- H16 Greedy
- G12 證明每次局部選擇的正確性
- O15 交換論證
- G13 用反例檢驗策略

### 34　競程入門

- F18 快速輸入輸出
- O16 建立自己的競賽程式模板
- G14 隨機產生小測資，讓暴力解與最佳化版本對拍
- N16 虛擬競賽
- N17 賽後補題與檢討

### Checkpoint 03　APCS 中高級 {#check-3}

做一組不標演算法的混合題。寫出暴力解的成本，再說明選用的演算法省下哪些重複工作。賽後挑一題沒做完的題目，隔天重新獨立實作。

N06 APCS 中高級 · N03 完整程式識讀 · N09 CSES Introductory Problems · N10 Sorting and Searching 選題 · N11 AtCoder ABC A 至 C 題 · N13 Codeforces Div. 4

## Level 4　Algorithms & Data Structures {#level-4}

目標是把搜尋、資料結構、圖論與動態規劃組合起來，挑戰較大的輸入規模。

### 35　進階二分搜尋

- H08 二分搜答案與單調性
- H15 座標壓縮

### 36　堆積

- I07 Heap 的結構與操作
- F14 `priority_queue` 優先佇列

### 37　進階堆疊與佇列

- I05 單調堆疊
- I06 單調佇列

### 38　圖論

- J01 頂點、邊、方向與權重
- J02 鄰接矩陣與鄰接串列
- J03 圖上的 DFS、J04 圖上的 BFS
- J06 連通分量
- J07 環的偵測
- J08 二分圖判定

### 39　有向無環圖與搜尋延伸

- J09 DAG 與拓撲排序
- J10 多源 BFS

### 40　最短路徑

- J11 0-1 BFS
- J12 Dijkstra
- J13 Bellman-Ford
- J14 Floyd-Warshall

### 41　並查集與最小生成樹

- I13 Disjoint Set Union
- J15 最小生成樹
- J16 Kruskal
- J17 Prim

### 42　動態規劃入門

- K01 狀態、轉移與初始條件
- K02 記憶化搜尋
- K03 由小到大填表
- K04 一維 DP

### 43　二維動態規劃

- K05 二維 DP 與格子 DP
- K17 空間最佳化
- K18 從狀態還原解答

### 44　背包問題

- K06 0/1 背包
- K07 完全背包
- K08 多重背包

### 45　序列動態規劃

- K09 最長遞增子序列 LIS
- K10 最長共同子序列 LCS
- K11 編輯距離

### 46　圖上的動態規劃

- K13 DAG DP
- K14 樹形 DP
- J18 樹的直徑

### 47　數論

- L04 埃氏篩法
- L05 質因數分解
- L06 模運算
- L07 快速冪

### 48　組合數學

- L09 帕斯卡三角形
- L10 排容原理
- L11 鴿籠原理
- L12 基礎機率與期望值

### Checkpoint 04　APCS 高級 {#check-4}

挑一題圖論和一題動態規劃，分別說明圖如何建、狀態代表什麼。提交前估算時間與記憶體，賽後對照實際瓶頸。

N07 APCS 高級 · N10 CSES Sorting and Searching · N12 AtCoder ABC C、D 題 · N14 Codeforces Div. 3 · N16 虛擬競賽 · N17 賽後補題

## Level 5　Competitive Programming {#level-5}

從最近一場比賽卡住的題目選擇專題。遇到大量區間查詢可以從 Track A 開始，遇到樹上祖先查詢則從 Track B 開始。六條支線可以交錯練習。

### Track A　進階資料結構 {#track-a}

- I01 鏈結串列
- I08 雜湊表
- I14 Fenwick Tree / BIT
- I15 線段樹
- I16 延遲傳播
- I17 Sparse Table
- I19 平衡二元搜尋樹

### Track B　進階圖論 {#track-b}

- J19 倍增法 Binary Lifting
- J20 最近共同祖先 LCA
- J21 強連通分量 SCC
- J22 橋與割點
- J23 網路流
- J24 二分圖匹配

### Track C　進階動態規劃 {#track-c}

- K12 區間 DP
- K15 位元遮罩 DP
- K16 數位 DP

### Track D　進階演算法 {#track-d}

- H21 掃描線
- H22 折半枚舉 Meet in the Middle
- F15 `bitset`
- O17 互動題
- O18 構造題

### Track E　競程數學 {#track-e}

- L14 矩陣乘法
- L15 矩陣快速冪
- L16 賽局理論與 Nim
- L17 計算幾何、向量與叉積

### Track F　字串演算法 {#track-f}

- I18 字典樹 Trie
- M03 KMP
- M04 Z Algorithm
- M05 字串雜湊
- M06 Manacher
- M07 Aho-Corasick
- M08 後綴陣列

### Checkpoint 05　競賽與補題 {#check-5}

N12 AtCoder ABC D 至 F 題 · N14 Codeforces Div. 3 · N15 Codeforces Div. 2 · N16 虛擬競賽 · N17 賽後補題

每場挑一題記下卡住的原因、缺少的觀念和能推翻原做法的測資。隔幾天關掉題解重寫，再找一題不同敘述但使用相同技巧的題目。

## Advanced C++　選修 {#optional}

完成第 15 章函式後即可開始。想先練 APCS 模擬題，可以直接接著讀第 16 章。

### 選修 01　記憶體

- E10 [指標與記憶體位址](snakify/pointers.md)
- E11 陣列與指標的關係
- E13 堆疊與動態配置區
- E12 動態記憶體配置
- O08 淺複製與深複製

### 選修 02　進階函式

- E07 函式多載
- F05 Lambda 擷取與進階應用
- F17 模板

### 選修 03　物件導向

- F02 結構體
- F03 [類別與物件導向程式設計](APCS/object_oriented_programming.md)

延伸主題包括建構子、解構子、繼承、多型、智慧指標與 RAII。

## 每章怎麼練 {#practice}

1. 閱讀觀念，先自己預測範例的輸出，再對照 2 至 3 個示範。
2. 做 3 至 5 題單一觀念題，再做 3 至 5 題需要結合不同技巧的題目。
3. 選 1 至 2 題挑戰題，穿插 2 至 3 題前面章節的混合練習。
4. 關掉提示與題解，獨立完成 1 至 2 題驗收題。若卡住，記下第一個無法自己完成的步驟，回到對應章節。

題數可隨熟悉程度調整。[Snakify](snakify/index.md) 適合練語法，[Butterfly Judger](https://danny-owo.github.io/butterfly_judger/) 的 Butterfly Flying Practice 可以補強單一觀念。[ZeroJudge](ZeroJudge/index.md) 適合練 APCS 綜合實作，[CSES](CSES_problem_set/index.md) 適合依演算法選題。想練限時解題，可以選 [AtCoder](https://atcoder.jp/contests/) 或 [Codeforces](https://codeforces.com/contests)，賽後再查[本站 AtCoder 題解](AtCoder/index.md)。
