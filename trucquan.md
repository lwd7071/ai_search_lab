# CHIẾN LƯỢC HIỂN THỊ VÀ KIẾN TRÚC GIAO DIỆN TRỰC QUAN (AI SEARCH LAB)

Tài liệu này tổng hợp phân tích, đánh giá kiến trúc giao diện hiện tại của hệ thống **AI Search Lab**, đồng thời làm rõ chiến lược hiển thị chuyên biệt cho từng nhóm thuật toán nhằm phơi bày trọn vẹn bản chất toán học, quản lý bộ nhớ và logic ra quyết định bên trong.

---

## 1. ĐÁNH GIÁ TỔNG QUAN GIAO DIỆN HIỆN TẠI (UI ĐÃ OK CHƯA?)

Giao diện (UI) của chúng ta hiện tại (**được định nghĩa trong `ui.py`**) đã đạt mức **cực kỳ xuất sắc (Excellent)** và đáp ứng hoàn hảo yêu cầu trực quan hóa cho một hệ thống lab trí tuệ nhân tạo chuyên sâu:
- **Thiết kế hiện đại & Chuyên nghiệp:** Sử dụng bảng màu xám/xanh thanh lịch (`#eef2f7`, `#ffffff`, `#2563eb`), font chữ chuẩn mực (`Segoe UI`, `Consolas`), bố cục chia panel rõ ràng giúp người dùng dễ dàng theo dõi lượng thông tin lớn mà không bị ngợp.
- **Tính linh hoạt & Tương tác cao:** Hỗ trợ chạy chế độ Đơn hoặc Nhiều Run song song (tối đa 3 Run) để dễ dàng so sánh hiệu suất các thuật toán/trạng thái khác nhau. Bố trí các nút điều khiển tốc độ dạng trượt (`Scale`), nút chạy tự động/tạm dừng và mẹo bấm trực tiếp vào Textbox để sửa trạng thái.
- **Cập nhật UX tinh tế gần đây:** Đã mở rộng Combobox chọn thuật toán từ `width=32` lên `width=52`, giúp tất cả các tên thuật toán phức tạp và dài nhất (như `[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)` hay `[Môi trường phức tạp] Tìm kiếm trực tuyến (Online)`) hiển thị trọn vẹn, không bị cắt cụt.

### Điểm chung bắt buộc (Đã hoàn thiện 100% trên mỗi Step)

```
+-------------------------------------------------------------+
|  Run 1                                                      |
|  +---+ +---+ +---+                                          |
|  | 1 | | 2 | | 3 |    ✅ Board 3x3 trực quan (Màu Tile rõ ràng)  |
|  +---+ +---+ +---+    ✅ Số bước / tổng bước (1/15)         |
|  | 4 | | 5 | | 6 |    ✅ Action vừa thực hiện (S0 -Up-> S1) |
|  +---+ +---+ +---+    ✅ Thông số đặc trưng (g/h/f, T, Explored...) |
|  | 7 | | 8 | | _ |                                          |
|  +---+ +---+ +---+                                          |
|  Hành động: S0 --Up--> S1                                   |
|  g=1 h=2 | Explored=12 | Frontier=5                         |
+-------------------------------------------------------------+
```
- **Board 3x3 trực quan:** Được vẽ sắc nét bằng Canvas. Các ô cờ có màu xanh lam (`#2563eb`), ô trống có màu xám nhạt (`#dbe3ec`) và tự động chuyển sang màu xanh lá (`#16a34a`) khi đạt trạng thái đích (Goal).
- **Số bước / Tổng bước:** Khung `step_label` liên tục cập nhật chỉ số chính xác (ví dụ: `1/15 (Đích)` hoặc `12/12 (Kết thúc/Bế tắc)`).
- **Action vừa thực hiện:** Dòng `action_label` minh họa rõ ràng nguồn gốc và thao tác (ví dụ: `S0 --Up--> S1` hoặc `BẮT ĐẦU`).
- **Thông số đặc trưng của thuật toán:** Cung cấp đầy đủ các chuỗi chỉ số `g`, `h`, `f` và trường `extra_label` (Đo lường) hiển thị động các thông số chuyên sâu (như `Explored`, `Threshold`, `T`, `delta`, `Minimax_Val`, `conflicts`...).

---

## 2. CHIẾN LƯỢC HIỂN THỊ CHUYÊN SÂU THEO TỪNG NHÓM THUẬT TOÁN

Vì mỗi nhóm thuật toán có **bản chất hoàn toàn khác nhau**, giao diện `ui.py` đã tận dụng tối đa hệ thống Tab (`Notebook`) và hệ thống thông điệp ghi chú (`note`, `metrics`) để truyền tải trọn vẹn diễn biến logic.

```mermaid
graph TD
    UI[AI Search Lab UI] --> UI_INF[Uninformed / Informed: Expand, Explored & Frontier]
    UI --> UI_LOC[Local Search: Biến thiên h, Beam k & Kẹt/Restart]
    UI --> UI_CSP[CSP: Chuỗi gán biến & Tỉa miền]
    UI --> UI_CMP[Complex Env: Cỡ Belief State & Bộ lọc cảm biến]
    UI --> UI_ADV[Adversarial: Lượt MAX/MIN, Depth & Utility cây]
```

### 1. Nhóm Uninformed / Informed Search (BFS, DFS, A*, IDA*, Bidirectional...)
> **Bản chất:** Quá trình duyệt cây/đồ thị tìm kiếm thông qua việc mở rộng nút (expand node) và quản lý tập biên (Frontier) cũng như tập đã duyệt (Explored).

- **Hiển thị từng bước expand node:** Giao diện tập trung hiển thị trạng thái của nút đang được duyệt chính (`current`).
- **Tab Biên (Frontier):** Tab `Biên (Frontier) / Chùm` hiển thị trực tiếp danh sách các nút đang chờ trong hàng đợi (`deque` hoặc `Min-Heap`). Người dùng có thể đếm và quan sát Frontier còn lại bao nhiêu node, trạng thái và giá trị ưu tiên của từng node.
- **Thông số `g(n)`, `h(n)`, `f(n)`:** Bảng thông tin bên phải hiển thị rõ các thành phần chi phí của nút đang xét.
- **[Kế hoạch bổ sung] Hiển thị số nút đã duyệt (`Explored = N`):** 
  - Khung `metrics` và dòng `note` sẽ bổ sung chỉ số `Explored=...` bên cạnh `Frontier=...`.
  - *Ý nghĩa:* Việc hiển thị đồng thời `Explored=N` và `Frontier=M` phơi bày trực quan sự chênh lệch khủng khiếp về bộ nhớ tiêu tốn giữa BFS (nơi Explored và Frontier tăng bùng nổ theo $O(b^d)$) so với DFS / IDS (nơi Frontier và Explored được giữ ở mức $O(bm)$).
- **[Kế hoạch bổ sung] Hiển thị ngưỡng Threshold trong IDA*:**
  - Dòng `note` và `metrics` của thuật toán IDA* sẽ làm nổi bật sự biến thiên của ngưỡng: `Threshold hiện tại = X → tăng lên Y` (với Y là giá trị vượt ngưỡng nhỏ nhất `min_exceeded`).
  - *Ý nghĩa:* Đây chính là linh hồn của IDA*, giúp người xem thấy rõ thuật toán đang dò dẫm từng mức chi phí ra sao trước khi mở rộng tầng sâu hơn.
- **[Kế hoạch bổ sung] Chiến lược hiển thị Bidirectional Search (Tìm kiếm 2 chiều):**
  - **Board Canvas chính hiển thị cái nào?** Canvas chính sẽ **show trạng thái của chiều Tiến (Forward)**, trong khi toàn bộ danh sách trạng thái của **chiều Lùi (Backward)** được hiển thị song song đầy đủ trong **Tab Biên (Frontier)**.
  - Khung `note` sẽ tóm tắt 2 biên song song: `Biên Tiến (Forward)=N nút | Biên Lùi (Backward)=M nút`.
  - Khi 2 chiều gặp nhau, dòng `note` sẽ đổi sang trạng thái nổi bật: `🎉 ĐÃ GIAO NHAU TẠI: 123/456/780 (Nối thành công đường đi!)`.

### 2. Nhóm Local Search (Hill Climbing, Simulated Annealing, Beam, Random Restart...)
> **Bản chất:** Hành trình di chuyển liên tục từ đỉnh này sang đỉnh khác trong không gian trạng thái, không quan tâm đến đường đi quá khứ mà chỉ chú trọng tìm cực đại/tối ưu.

- **Hành trình di chuyển liên tục:** Giao diện hiển thị trực tiếp trạng thái hiện tại trên con đường leo đồi.
- **Biến thiên `h(n)`:** Dòng `note` phản ánh ngay sự sụt giảm/tăng lên của heuristic sau bước đi (Ví dụ: `Chọn láng giềng tốt nhất S1 (h: 5 -> 3)`).
- **Với Luyện kim mô phỏng (Simulated Annealing):** Khung `extra_label` và `note` hiển thị chi tiết nhiệt độ `T`, độ biến thiên `delta`, xác suất chấp nhận `p`, giá trị `random`, và kết luận rõ ràng là `Chấp nhận` hay `Từ chối` láng giềng.
- **[Kế hoạch bổ sung] Chiến lược hiển thị Local Beam Search ($k=3$ nút):**
  - Trên Board Canvas chính: Hiển thị 1 board đại diện cho nút có $h(n)$ tốt nhất trong chùm hiện tại.
  - Trong Tab `Biên (Frontier) / Chùm` & dòng `note`: Liệt kê trọn vẹn thông tin của cả $k=3$ nút song song (Ví dụ: `Chùm k=3: [123/456/780 (h=2), 123/456/078 (h=3), 123/056/478 (h=4)]`). Trình bày tường minh quá trình gộp láng giềng và bứt tốp chọn ra 3 ứng viên xuất sắc nhất.
- **Highlight kẹt Local optima / Restart & Bộ đếm Explored:** 
  - Khi bị kẹt, dòng `note` sẽ xuất hiện dòng chữ cảnh báo: `Dừng ở điểm cực đại/tối ưu cục bộ`.
  - **Quản lý bộ đếm Explored khi Random Restart:** Để tối ưu hóa trải nghiệm đọc, hệ thống áp dụng chiến lược hiển thị kép: `Explored = [Số nút lần này] (Tổng: [Cộng dồn])`, ví dụ: `Explored = 45 (Tổng: 210)`. Như vậy, người dùng vừa dễ theo dõi tiến độ của mốc restart hiện tại (reset về 0 mỗi lần restart), vừa nắm được tổng chi phí thực tế mà toàn bộ quá trình tìm kiếm đã tiêu tốn!
  - Tab `Tóm tắt Lần chạy` và dòng `note` liên tục tường thuật các mốc khởi động lại: `Khởi động lại #1 bị kẹt; chuyển sang lần tiếp theo` và `Khởi động lại #2: bắt đầu...`.

### 3. Nhóm CSP (Backtracking, Forward Checking, Min-Conflicts, AC-3...)
> **Bản chất:** Bài toán thỏa mãn ràng buộc thông qua quá trình gán biến tuần tự (chuỗi 15 hành động) và thu hẹp miền giá trị.

- **Quá trình gán biến:** Giao diện hiển thị chuỗi hành động đã gán cho đến bước hiện tại thông qua chuỗi `assignment` (Ví dụ: `A: ['Up', 'Left', 'Down']`).
- **Highlight lý do Prune / Backtrack:** Khi thuật toán quyết định cắt tỉa hoặc quay lui, dòng `note` giải thích tường minh nguyên nhân toán học (Ví dụ với FC: `A: ['Up'] | h=5, rem=3 (ĐÃ TỈA)` - chỉ rõ heuristic h=5 lớn hơn số bước còn lại rem=3 nên nhánh này vô nghiệm).
- **Thu hẹp miền giá trị (AC-3 / FC):** Khung `note` hiển thị cấu trúc miền giá trị `D=...` (Ví dụ: `D=UDLR/UDL/UDLR...`), minh họa việc các hành động vi phạm ràng buộc đối lập đã bị loại bỏ khỏi miền của biến kế tiếp.

### 4. Nhóm Complex Environments (Belief State, Partial Obs, Online LRTA*...)
> **Bản chất:** Môi trường không chắc chắn hoặc thiếu quan sát, tác tử phải lập luận trên tập hợp các trạng thái khả dĩ (Belief State) hoặc học trực tuyến.

- **Hiển thị số lượng trạng thái trong Belief:** Khung `extra_label` (Đo lường) và dòng `note` luôn hiển thị chỉ số `Cỡ belief (belief_size)` và `h_max` (Ví dụ: `Cỡ belief=12, h_max=4`).
- **Sự thay đổi của Belief trước/sau khi Action:** Cho thấy việc áp dụng các hành động đã giúp gom (hội tụ) số lượng trạng thái từ lớn về nhỏ. Dòng `note` liệt kê nhanh danh sách rút gọn của các thế cờ trong belief: `Trạng thái: [123/456/780, 123/456/078...]`.
- **Hiển thị kết quả cảm biến (Partial Obs):** Với thuật toán quan sát một phần, dòng `note` xuất hiện nội dung cảm biến thực tế `Quan sát=((1, 1, 0), (1, 2, 6)...)` và thông báo rõ việc tập belief đã được gọt giũa và thu nhỏ tức thì nhờ khớp với kết quả cảm biến.

### 5. Nhóm Adversarial Search (Minimax, Alpha-Beta, Expectimax...)
> **Bản chất:** Cây trò chơi đối kháng giữa Tác tử và Đối thủ (hoặc Môi trường ngẫu nhiên) nhằm cạnh tranh giá trị tiện ích (Utility).

- **Hiển thị lượt MAX hay MIN đang đi:** Khung `extra_label` (Đo lường) và dòng `note` hiển thị rành mạch vai trò của lượt đi hiện tại: `Player=MAX (Tác tử)` hoặc `Player=MIN (Đối thủ)` (với Expectimax là `CHANCE (Môi trường)`).
- **[Kế hoạch bổ sung] Hiển thị Depth Counter (`depth=2/4`):**
  - Khung `metrics` và dòng `note` sẽ bổ sung thêm bộ đếm tầng: `Depth=2/4` (hoặc `Depth=1/2`).
  - *Ý nghĩa:* Giúp người quan sát biết chính xác thuật toán đang đệ quy xuống tầng thứ mấy trong cây cờ đối kháng, phơi bày rõ cấu trúc cây duyệt.
- **Giá trị Utility của từng nhánh:** Dòng `note` công bố trực tiếp giá trị định giá của cây trò chơi (Ví dụ: `Giá trị cây Minimax=-2` hoặc `Giá trị kỳ vọng=-3.50`).
- **Highlight nhánh bị cắt tỉa (Alpha-Beta):** Dòng `note` hiển thị thông số định giá `AlphaBeta_Val` và tường minh nước đi được chọn nhờ cơ chế cắt tỉa alpha-beta hiệu quả cao (giúp mở rộng độ sâu duyệt lên `max_depth=4` thay vì `2`).

---

## 3. TỔNG HỢP CHIẾN LƯỢC VÀ KẾ HOẠCH NÂNG CẤP (IMPLEMENTATION PLAN)

Bảng tổng hợp dưới đây bao gồm các chiến lược hiển thị hiện có và kế hoạch bổ sung hoàn thiện nhằm đạt mức độ trực quan hóa hoàn hảo 100%:

| Nhóm Thuật Toán | Trạng Thái Giao Diện | Chiến Lược Hiển Thị & Kế Hoạch Bổ Sung (Plan) |
|---|---|---|
| **Uninformed / Informed** | ✅ Tốt, thêm explored count | Hiển thị từng bước expand, size của Frontier. **[Kế hoạch]** Thêm `Explored = N` để minh họa rõ sự tiêu tốn bộ nhớ giữa BFS vs DFS vs IDS. |
| **Local Search** | ✅ Rất tốt | Hiển thị hành trình leo đồi, biến thiên $h(n)$ ($h: 5 \rightarrow 3$). Với SA hiển thị đầy đủ $T, \Delta E, P, \text{random}$ và kết luận Accept/Reject. **[Kế hoạch]** Random Restart hiển thị Explored dạng kép: `Explored = [Lần này] (Tổng: [Cộng dồn])` để vừa dễ đọc vừa thấy tổng chi phí. |
| **CSP** | ✅ Tốt | Hiển thị chuỗi gán biến `assignment`. Highlight tường minh lý do khi Prune/Backtrack (ví dụ $h > \text{rem}$). Hiển thị sự thu hẹp miền giá trị $D$. |
| **Complex Env** | ✅ Tốt | Hiển thị số lượng trạng thái `belief_size` và $h_{max}$. Trực quan hóa sự thay đổi belief trước/sau khi action. Partial Obs hiển thị rõ kết quả cảm biến. |
| **Adversarial** | ⚠️ Thêm depth counter | Hiển thị lượt đi MAX/MIN/CHANCE, giá trị tiện ích (utility). **[Kế hoạch]** Bổ sung bộ đếm `Depth = 2/4` để làm rõ độ sâu của cây trò chơi. |
| **IDA\*** | ⚠️ Thêm threshold | Cắt tỉa theo ngưỡng. **[Kế hoạch]** Làm nổi bật sự tăng ngưỡng qua từng vòng: `Threshold hiện tại = X` $\rightarrow$ `tăng lên Y` (với Y là min exceeded). |
| **Bidirectional** | ⚠️ Bổ sung chiến lược rõ | Tìm kiếm 2 chiều. **[Kế hoạch]** Canvas show trạng thái chiều Tiến, chiều Lùi hiển thị đầy đủ trong Tab Biên (Frontier). Hiển thị 2 frontier song song và highlight rực rỡ thời điểm 2 chiều **giao nhau**. |
| **Local Beam** | ⚠️ Làm rõ hiển thị $k$ nút | Duy trì $k=3$ nút. **[Kế hoạch]** Trên Canvas show 1 board tốt nhất, đồng thời trong Tab `Biên (Frontier) / Chùm` và dòng `note` liệt kê trọn vẹn thông tin/trạng thái của cả 3 nút song song. |

---

## 4. KẾT LUẬN

Sự kết hợp giữa nền tảng giao diện đồ họa hiện đại của `ui.py` (với nâng cấp `width=52` của Combobox) và kế hoạch bổ sung các tham số đặc trưng sâu sắc (Explored count, Threshold, Depth counter, 2-way frontier, Beam list, Dual Explored counter) sẽ biến **AI Search Lab** thành một công cụ trực quan hóa thuật toán AI mang đẳng cấp quốc tế, phục vụ hoàn hảo cho công tác nghiên cứu, giảng dạy và demo thực tế.
