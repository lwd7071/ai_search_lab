# KIẾN TRÚC VÀ HƯỚNG DẪN THIẾT KẾ GIAO DIỆN (UI/UX DESIGN & IMPLEMENTATION SPEC)

Tài liệu này không tập trung vào việc "hiển thị cái gì" (đã được định nghĩa trong `trucquan.md`), mà đi sâu vào kiến trúc kỹ thuật, chuẩn dữ liệu (Step Schema) và giải pháp cụ thể về **"HIỂN THỊ NHƯ THẾ NÀO"** (Các widget Tkinter, cấu trúc bố cục, bản lề dựng hình Canvas, cơ chế quản lý đa luồng Run, và cơ chế Binding dữ liệu) trong dự án **AI Search Lab**.

---

## 1. TỔNG QUAN KIẾN TRÚC GIAO DIỆN VÀ BỐ CỤC (LAYOUT HIERARCHY)

Hệ thống giao diện được xây dựng trên nền tảng `Tkinter` (kết hợp các widget nâng cao `ttk`), tuân thủ mô hình phân cấp container chặt chẽ để đảm bảo khả năng mở rộng và giao diện mượt mà trên kích thước cửa sổ mặc định `1380x850`.

```
+-----------------------------------------------------------------------------------------+
| [Header Frame]  (Algo Combobox | width=52) (Run Start/Reset) (Auto Pause/Play) (Speed)  |
+-----------------------------------------------------------------------------------------+
| [Body Frame / PanedWindow]                                                              |
| +-----------------------------------------------+ +-----------------------------------+ |
| | [Canvas Workspace] (50% - 60% Width)          | | [Notebook Workspace] (40% - 50%)  | |
| |                                               | | +-------------------------------+ | |
| |  Run 1: [Step Label]      Run 2: [Step Label] | | | (Tab 1: Nút con) (Tab 2: Biên)| | |
| |  +---+ +---+ +---+        +---+ +---+ +---+   | | +-------------------------------+ | |
| |  | 1 | | 2 | | 3 |        | 1 | | 2 | | 3 |   | | | [Text Widget / Scrollbar]   | | |
| |  +---+ +---+ +---+        +---+ +---+ +---+   | | | === HÀNG ĐỢI FRONTILER ===  | | |
| |  | 4 | | 5 | | 6 |        | 4 | | 5 | | 6 |   | | | 1. 123/456/780 (f=3, h=1)   | | |
| |  +---+ +---+ +---+        +---+ +---+ +---+   | | | 2. 123/456/078 (f=4, h=2)   | | |
| |  | 7 | | 8 | | _ |        | 7 | | 8 | | _ |   | | |                             | | |
| |  +---+ +---+ +---+        +---+ +---+ +---+   | | |                             | | |
| |  [Action / Metrics]       [Action / Metrics]  | | +-------------------------------+ | |
| +-----------------------------------------------+ +-----------------------------------+ |
+-----------------------------------------------------------------------------------------+
```

### Triết lý phân mảnh Bố cục (Layout Modules)
1. **Main Container (`main_container`):** Gói toàn bộ giao diện, quản lý tự động căn lề bằng `pack(fill="both", expand=True)`.
2. **Top Control Bar (`header_frame`):**
   - Đặt trên cùng (`pack(side="top", fill="x")`).
   - `Algo Combobox`: `ttk.Combobox` với thuộc tính `width=52` (đã nâng cấp), `state="readonly"` nhằm hiển thị toàn bộ tên các thuật toán dài.
   - `Buttons`: Các nút `ttk.Button` điều khiển Khởi động, Dừng, và Tạm dừng.
   - `Speed Scale`: `ttk.Scale` trượt ngang từ `50ms` đến `1000ms`, cho phép tinh chỉnh tốc độ mô phỏng trực tiếp mà không ngắt luồng.
3. **Content Workspace (`body_frame`):**
   - Cấu trúc sử dụng `ttk.PanedWindow` (hoặc 2 Frame độc lập `pack(side="left", fill="both", expand=True)`).
   - Chia làm hai mảng chính: **Canvas Trực quan** (hiển thị hình ảnh bàn cờ) và **Bảng Notebook** (hiển thị mảng text/dữ liệu phân tích).

---

## 2. HỆ THỐNG THIẾT KẾ ĐỒ HỌA (DESIGN SYSTEM & TYPOGRAPHY)

Để giao diện đạt mức **cao cấp (Premium)** và chuẩn hóa trải nghiệm UX, hệ thống áp dụng bộ nguyên tắc thị giác (Design System) cụ thể:

### Bảng màu chuẩn (Color Palette)
- `bg_main`: `#eef2f7` (Xám nhạt dịu mắt cho nền tổng thể).
- `bg_frame`: `#ffffff` (Trắng tinh khiết cho các thẻ, bảng và khung Tab).
- `fg_text`: `#1e293b` (Đen than chì cho văn bản chính, đảm bảo tiêu chuẩn tương phản WCAG).
- `tile_normal`: `#2563eb` (Xanh lam hoàng gia đậm cho các ô số bình thường).
- `tile_empty`: `#dbe3ec` (Xám tro chìm cho ô trống `0`).
- `tile_goal`: `#16a34a` (Xanh lá ngọc lục bảo rực rỡ khi ô/trạng thái chạm đích).
- `highlight_prune`: `#ef4444` (Đỏ cảnh báo khi hệ thống quyết định Tỉa nhánh / Prune / Bế tắc).

### Hệ thống Font chữ (Typography)
- `Font Header`: `Segoe UI`, 14pt, Bold (Tiêu đề chính, tên Run).
- `Font Controls`: `Segoe UI`, 11pt, Normal/Bold (Label nút, Combobox).
- `Font Bàn cờ (Tile Number)`: `Segoe UI`, 28pt, Bold (Kích thước lớn tạo điểm nhấn sắc nét trên Canvas).
- `Font Log & Bảng dữ liệu`: `Consolas`, 10pt (Font Monospace chiều rộng cố định, bắt buộc dùng trong Tab Notebook để dễ dàng căn lề và so sánh ma trận dữ liệu).

---

## 3. CHUẨN CẤU TRÚC DỮ LIỆU STEP (STEP DICT SCHEMA)

Để giao diện hiển thị chính xác và đồng bộ giữa các mô-đun thuật toán khác nhau, mọi thuật toán trong hệ thống **bắt buộc** phải tuân thủ việc sinh dữ liệu theo schema dict dưới đây tại mỗi bước (step):

```python
step = {
    "state": tuple,        # Bàn cờ 3x3 (tuple 2 chiều) hoặc frozenset (cho Belief State)
    "action": str,         # Hành động vừa thực hiện, VD: "Up" / "BẮT ĐẦU" / "S0 --Up--> S1"
    "g": int,              # Chi phí tích lũy từ Start đến hiện tại (g_cost)
    "h": int,              # Ước lượng Heuristic (Manhattan) từ hiện tại đến đích
    "f": int,              # Hàm định giá f(n) = g(n) + h(n) (hoặc g + w*h)
    "note": str,           # Ghi chú chuyên sâu: Lý do chọn node, tỉa nhánh, kẹt optima, miền D...
    "metrics": str,        # Chuỗi thống kê động: Explored=..., Frontier=..., T=..., Depth=...
    "frontier": list,      # Hàng đợi các nút đang nằm chờ trong tập Biên / Chùm
    "children": list,      # Danh sách láng giềng / con hợp lệ được sinh ra tại bước này
    "path": list,          # Chuỗi đường đi từ Start đến trạng thái hiện tại
}
```
*Lưu ý cho AI / Lập trình viên:* Cấu trúc này đảm bảo `ui.py` có thể bóc tách trọn vẹn dữ liệu cho cả Canvas đồ họa lẫn hệ thống Tab phân tích.

---

## 4. CƠ CHẾ DỰNG HÌNH VÀ BINDING DỮ LIỆU (CANVAS MULTI-RUN RENDERING)

Điểm cốt lõi trong cơ chế "hiển thị như thế nào" nằm ở thuật toán chia khung tự động trên `tk.Canvas` trong hàm `draw_multi_boards`.

```mermaid
graph TD
    RENDER[Canvas.delete 'all'] --> GET_RUNS[Hệ thống đọc số lượng Run hoạt động: N = 1, 2, 3]
    GET_RUNS --> CALC_ZONES[Chia chiều rộng Canvas thành N vùng độc lập]
    CALC_ZONES --> DRAW_LOOP[Lặp qua từng Vùng Zone_i]
    DRAW_LOOP --> DRAW_STEP[Vẽ step_label ở trên cùng Zone_i]
    DRAW_STEP --> DRAW_TILES[Tính toán tâm, vẽ 9 ô Tile 3x3]
    DRAW_TILES --> DRAW_METRICS[Vẽ action_label và Bảng thông số metrics ở đáy Zone_i]
```

### Quy trình Kỹ thuật Dựng hình chi tiết:
1. **Xóa bộ đệm (Canvas Wipe):** Bắt đầu mỗi bước vẽ, gọi `canvas.delete("all")` để dọn dẹp các artifact cũ.
2. **Tính toán Tọa độ Động (Dynamic Partitioning):**
   - Đọc kích thước hiện tại `w = canvas.winfo_width()` và `h = canvas.winfo_height()`.
   - Với $N$ Run ($N \in \{1, 2, 3\}$), chiều rộng mỗi vùng là `zone_w = w / N`. Tâm của Vùng thứ $i$ nằm tại `center_x = (i + 0.5) * zone_w`.
3. **Vẽ Bàn cờ (Tile Construct):**
   - Mỗi ô (Tile) có `tile_size = 70` pixel, khoảng cách giữa các ô `padding = 6` pixel.
   - Bàn cờ 3x3 chiếm tổng kích thước `(70*3 + 6*2) = 222` pixel.
   - Gọi `canvas.create_rectangle(x1, y1, x2, y2, fill=tile_color, outline="")` để vẽ viền ô.
   - Gọi `canvas.create_text(x_center, y_center, text=str(val), font=("Segoe UI", 28, "bold"), fill="white")` để khắc số lên ô.
4. **Hiển thị Bảng Thông số (Overlay Binding):**
   - Phía trên bàn cờ: Dùng `canvas.create_text` ghi `step_label` (`Run 1: Bước 5/15`).
   - Phía dưới bàn cờ: Bố trí 2 tầng text:
     - *Tầng 1:* `action_label` hiển thị bước đi (`S0 --Up--> S1`).
     - *Tầng 2:* `metrics` hiển thị chuỗi thông số chuyên sâu (`g=1 h=2 | Explored=12 | Frontier=5`).

---

## 5. CƠ CHẾ HIỂN THỊ ĐỘNG TRONG HỆ THỐNG TAB (NOTEBOOK POPULATION)

Hệ thống Tab bên phải đóng vai trò là "bộ vi xử lý thông tin", chuyển đổi các ma trận dữ liệu khổng lồ thành văn bản phân tích rõ ràng. Sử dụng `ttk.Notebook` chứa **5 widget `tk.Text`** (đính kèm `ttk.Scrollbar`).

```
+-----------------------------------------------------------------------------+
| [Nút con] [Biên (Frontier) / Chùm] [Đường đi] [Nhật ký Bước] [Tóm tắt Run]  |
+-----------------------------------------------------------------------------+
| === BIÊN TIẾN (FORWARD) [3 nút] ===                                         |
| 1. 123/456/780 | f=3 (g=1, h=2)                                             |
| 2. 123/456/078 | f=4 (g=1, h=3)                                             |
| 3. 123/056/478 | f=5 (g=1, h=4)                                             |
|                                                                             |
| === BIÊN LÙI (BACKWARD) [2 nút] ===                                         |
| 1. 123/804/765 | f=2 (g=1, h=1)                                             |
| 2. 123/840/765 | f=4 (g=1, h=3)                                             |
|                                                                             |
| [Scrollbar | ##################                                           ] |
+-----------------------------------------------------------------------------+
```

### Chức năng và Cơ chế Nạp Dữ liệu của 5 Tab Chính
Mỗi khi chuyển Step, hệ thống mở khóa widget `tk.Text` bằng `config(state="normal")`, xóa sạch bộ đệm `delete(1.0, END)`, chèn văn bản mới `insert(END, text)`, và khóa lại bằng `state="disabled"`.

1. **Tab 1: Nút con / Láng giềng (Children / Neighbors):**
   - Trích xuất dữ liệu từ `step_data["children"]`.
   - Hiển thị toàn bộ láng giềng hợp lệ sinh ra từ nút hiện tại: `[Hành động] -> Trạng thái | (h=..., f=...)`.
2. **Tab 2: Biên (Frontier) / Chùm (Beam):**
   - **Với thuật toán thông thường (A*, BFS...):** Lấy danh sách từ mảng `step_data["frontier"]`. Mỗi dòng định dạng chuẩn Monospace: `[Index]. [Trạng thái] | [Bảng chi phí g/h/f]`.
   - **Với Bidirectional Search:** Tách chuỗi thành 2 khối văn bản độc lập `=== BIÊN TIẾN (FORWARD) ===` và `=== BIÊN LÙI (BACKWARD) ===` đặt liền kề nhau để người dùng quan sát hai hàng đợi đồng thời.
   - **Với Local Beam Search:** Hiển thị rõ danh sách $k=3$ nút trong chùm hiện tại, đồng thời in ra danh sách láng giềng tổng hợp và chỉ rõ 3 nút chiến thắng trong mốc sàng lọc.
3. **Tab 3: Đường đi (Solution Path):**
   - Trích xuất từ `step_data["path"]`. Trình bày chuỗi hành động từ Start đến trạng thái hiện tại (hoặc Đích).
   - Minh họa rõ ràng bằng mũi tên: `Start -> Up (123/456/708) -> Left (123/456/078) -> ...`.
4. **Tab 4: Nhật ký Bước (Step Log):**
   - Trích xuất từ `step_data["note"]` và thông điệp hệ thống. Ghi nhận chi tiết từng mốc thay đổi toán học như `Threshold tăng lên Y`, `Tỉa nhánh do h > rem`, hoặc `Dừng ở cực đại cục bộ`.
5. **Tab 5: Tóm tắt Lần chạy (Run Summary):**
   - **Chức năng:** Tab đóng vai trò tổng kết và xuất báo cáo đo lường. Khi một Run kết thúc (dù là chạm Đích hay Bế tắc/Hết giới hạn), hệ thống tự động in ra bảng thống kê tổng thể của toàn bộ tiến trình.
   - **Nội dung báo cáo:** `Tổng số nút đã duyệt (Total Explored)`, `Độ sâu giải pháp (Solution Depth)`, `Max Frontier Size` (Bộ nhớ lớn nhất đã dùng), và `Tổng thời gian mô phỏng`.

---

## 6. CƠ CHẾ ĐỒNG BỘ VÀ XỬ LÝ SỰ KIỆN (EVENT LOOP & DIRECT BINDING)

Để đảm bảo UI không bao giờ bị "đơ" (freeze) trong lúc tính toán hoặc mô phỏng, hệ thống tuân thủ nguyên tắc xử lý sự kiện bất đồng bộ của Tkinter.

```mermaid
graph LR
    SCALE[Thanh trượt Scale] -->|Cập nhật speed_ms| TIMER[root.after speed_ms, auto_step]
    TIMER -->|Hết thời gian| STEP[Chuyển sang Step i+1]
    STEP -->|Nếu Auto-Play còn bật| TIMER
```

### 1. Vòng lặp Chạy tự động (Non-blocking Auto-Play)
- Tránh tuyệt đối việc sử dụng `time.sleep()` trong vòng lặp `while` (sẽ làm đóng băng giao diện Tkinter).
- Hệ thống sử dụng cơ chế `root.after(speed_ms, self.auto_step)`.
- Khi người dùng tương tác kéo thanh trượt `speed_scale`, biến `self.speed_ms` lập tức được thay đổi. Lần kích hoạt `root.after` tiếp theo sẽ tự động nhận khoảng thời养时间 mới, mang lại phản hồi mô phỏng mượt mà tức thì.

### 2. Tương tác Chỉnh sửa Trực tiếp (Direct Entry Binding)
- Khung nhập Start State và Goal State sử dụng widget `ttk.Entry`.
- Khi người dùng gõ chuỗi mới (Ví dụ: `123/804/765`) và bấm nút `Khởi động lại`, UI kích hoạt hàm `parse_state()` trong `common.py`.
- Hàm này dịch ngược chuỗi thành `tuple` 3x3, kiểm tra tính hợp lệ và xác thực khả năng giải (solvable) trước khi nạp vào mảng chạy của các thuật toán và kích hoạt chu trình dựng hình Canvas mới.

---

## 7. BẢNG TỔNG HỢP KIẾN TRÚC KỸ THUẬT (IMPLEMENTATION SUMMARY)

| Vấn Đề Thiết Kế | Giải Pháp Kiến Trúc & Widget Sử Dụng |
|---|---|
| **Window & Bố cục** | Sử dụng `Tkinter` + `ttk.PanedWindow`. Kích thước `1380x850`. Main Frame `fill="both", expand=True`. |
| **Combobox Thuật toán** | `ttk.Combobox(state="readonly", width=52)` đảm bảo hiển thị trọn vẹn mọi chuỗi tên thuật toán dài. |
| **Bảng Màu (Palette)** | `#eef2f7` (Nền), `#ffffff` (Card/Tab), `#2563eb` (Tile thường), `#dbe3ec` (Tile trống), `#16a34a` (Tile đích), `#ef4444` (Tỉa nhánh). |
| **Cơ chế Vẽ Multi-Run** | `tk.Canvas` chia động $N$ vùng ($N \in \{1,2,3\}$). Vẽ hình học Tile 70px + Padding 6px. |
| **Bảng Tab Phân Tích** | `ttk.Notebook` chứa 5 `tk.Text` + `ttk.Scrollbar`. Đặt font `Consolas 10pt` (Monospace) để đồng bộ cột. |
| **Vòng lặp Mô phỏng** | Vòng lặp bất đồng bộ `root.after(speed_ms, auto_step)` kết hợp `ttk.Scale` cập nhật `speed_ms` trực tiếp. |
| **Xác thực Đầu vào** | `ttk.Entry` kết hợp hàm xác thực `parse_state()` chuyển đổi chuỗi `123/456/780` thành `tuple` 3x3. |
| **Cấu trúc Dữ liệu Step** | Schema chuẩn dict chứa 10 keys: `state`, `action`, `g`, `h`, `f`, `note`, `metrics`, `frontier`, `children`, `path`. |
