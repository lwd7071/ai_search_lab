```
   ___  ____   ____                      __        __          __ 
  / _ |/  _/  / __/ ___  ___  ____ ____ / /   ____/ /  ___ _  / / 
 / __ |/ /   _\ \  / -_)/ _ `/ __// __// _ \ /___/ /__/ _ `/ / _ \
/_/ |_/___/ /___/ \__/\_,_/_/   \__//_//_/      /____/\_,_//_.__/ 
                                                                  
```

# 🤖 AI Search Lab - 8 Puzzle Visualizer

![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![GUI Framework](https://img.shields.io/badge/GUI-Tkinter-orange?style=for-the-badge)
![AI Subject](https://img.shields.io/badge/ARIN230585-Tr%C3%AD_Tu%E1%BB%87_Nh%C3%A2n_T%E1%BA%A1o-success?style=for-the-badge)
![Algorithms](https://img.shields.io/badge/Thu%E1%BA%ADt_to%C3%A1n-25%2B-9333ea?style=for-the-badge)

**Môn học:** Trí Tuệ Nhân Tạo (ARIN230585)  
**Sinh viên:** Lương Viết Vĩ Đông - MSSV: 24110202  

---

## 1. 🌟 Giới thiệu dự án

**AI Search Lab** là một hệ thống thí nghiệm và trực quan hóa thuật toán Trí Tuệ Nhân Tạo chuyên nghiệp, được xây dựng xoay quanh bài toán kinh điển **8-puzzle** (Trò chơi xếp hình 8 ô trên lưới 3x3).

### 🎯 Mục tiêu & Đặc điểm nổi bật:
- **Minh bạch hóa AI (AI Transparency):** Giúp người dùng quan sát chi tiết "bên dưới tảng băng chìm" của các thuật toán: từ cách bung nút (expand), quản lý biên (frontier), cập nhật heuristic, cho đến việc theo dõi miền giá trị và cắt tỉa nhánh.
- **Giải quyết bài toán 8-puzzle đa môi trường:** Không chỉ dừng lại ở các phương pháp tìm kiếm truyền thống, hệ thống nới rộng bài toán 8-puzzle sang các môi trường nâng cao như: *Không gian láng giềng cục bộ*, *Môi trường quan sát một phần / bất định (Belief States)*, *Hài lòng ràng buộc (CSP)* và *Cạnh tranh đối kháng (Adversarial)*.
- **Hỗ trợ thực thi đa luồng (Multi-Run):** Cho phép chạy và so sánh trực quan tối đa 3 cấu hình Bắt đầu (Start States) song song trên cùng một màn hình đồ họa.

---

## 2. 🧮 Danh sách thuật toán (25+)

Dự án triển khai toàn diện hơn 25 thuật toán được chia thành 6 nhóm đặc trưng:

### 🟢 Nhóm 1: Tìm kiếm không thông tin (Uninformed Search)
- **`[Không thông tin] BFS`**: Duyệt theo chiều rộng, mở rộng từng tầng, đảm bảo tìm nghiệm tối ưu (đường đi ngắn nhất).
- **`[Không thông tin] DFS`**: Duyệt theo chiều sâu, ưu tiên đi sâu hết mức vào một nhánh trước khi quay lui.
- **`[Không thông tin] Tìm kiếm sâu hạn chế (DLS)`**: Tìm kiếm theo chiều sâu với giới hạn độ sâu $L$, tránh lặp vô hạn.
- **`[Không thông tin] Sâu dần (IDS)`**: Tìm kiếm sâu dần bằng cách lặp lại DLS với giới hạn tăng dần, kết hợp ưu điểm của BFS và DFS.
- **`[Không thông tin] Chi phí đồng nhất (UCS)`**: Tìm kiếm chi phí đồng nhất, luôn ưu tiên mở rộng nút có chi phí $g(n)$ thấp nhất.
- **`[Không thông tin] Tìm kiếm hai chiều`**: Tìm kiếm đồng thời từ Bắt đầu (Tiến) và Đích (Lùi), giảm tối đa không gian duyệt; highlight giao điểm tự động.

### 🔵 Nhóm 2: Tìm kiếm có thông tin (Informed Search)
- **`[Có thông tin] Tìm kiếm tham lam (Greedy)`**: Duyệt tham lam, ưu tiên chọn nút có giá trị heuristic $h(n)$ nhỏ nhất (gần đích nhất).
- **`[Có thông tin] Tìm kiếm A*`**: Tìm kiếm tối ưu kết hợp hàm đánh giá $f(n) = g(n) + h(n)$.
- **`[Có thông tin] Tìm kiếm A* có trọng số`**: Biến thể của A* với $f(n) = g(n) + W \cdot h(n)$ ($W > 1$), tăng tốc độ tìm kiếm bằng cách hy sinh tính tối ưu tuyệt đối.
- **`[Có thông tin] Tìm kiếm IDA*`**: Phiên bản tiết kiệm bộ nhớ của A*, lặp lại tìm kiếm theo chiều sâu với ngưỡng cutoff $threshold$ tăng dần.

### 🟠 Nhóm 3: Tìm kiếm cục bộ (Local Search)
- **`[Cục bộ] Leo đồi đơn giản`**: Leo đồi đơn giản, chọn láng giềng đầu tiên có $h(n)$ tốt hơn trạng thái hiện tại.
- **`[Cục bộ] Leo đồi dốc nhất`**: Leo đồi dốc nhất, đánh giá toàn bộ láng giềng và chọn trạng thái có $h(n)$ tốt nhất.
- **`[Cục bộ] Leo đồi ngẫu nhiên (Stochastic)`**: Leo đồi ngẫu nhiên, chọn láng giềng tốt hơn với xác suất phụ thuộc vào mức độ cải thiện.
- **`[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)`**: Mô phỏng quá trình hạ nhiệt, chấp nhận bước đi lùi với xác suất $P = e^{-\Delta E / T}$ để thoát khỏi cực trị cục bộ.
- **`[Cục bộ] Tìm kiếm chùm cục bộ (Local Beam)`**: Tìm kiếm chùm cục bộ, duy trì tập $k$ trạng thái tốt nhất (Beam size) qua mỗi vòng lặp.
- **`[Cục bộ] Leo đồi khởi động lại ngẫu nhiên`**: Leo đồi khởi động lại ngẫu nhiên, reset về trạng thái mới khi bị kẹt tại đỉnh cục bộ kèm theo dõi bộ đếm duyệt cộng dồn.

### 🟣 Nhóm 4: Môi trường phức tạp (Complex Environment)
- **`[Môi trường phức tạp] Tìm kiếm AND-OR`**: Tìm kiếm trong môi trường bất định, xử lý các nút hành động (OR) và nút phản hồi môi trường (AND).
- **`[Môi trường phức tạp] Tìm kiếm không quan sát`**: Duyệt không cảm biến (tuyệt đối), duy trì tập trạng thái niềm tin (Belief State) để suy luận nghiệm.
- **`[Môi trường phức tạp] Tìm kiếm quan sát một phần`**: Duyệt quan sát một phần (Percepts), thu hẹp tập niềm tin dựa trên thông tin cảm biến quan sát được.
- **`[Môi trường phức tạp] Tìm kiếm trực tuyến (Online)`**: Duyệt trực tuyến, tác nhân vừa thực thi vừa khám phá và gỡ rối không gian trạng thái động.

### 🟡 Nhóm 5: Hài lòng ràng buộc (CSP - Constraint Satisfaction Problems)
- **`[CSP] Quay lui (Backtracking)`**: Duyệt quay lui kết hợp kiểm tra ràng buộc sớm sau mỗi bước gán biến.
- **`[CSP] Kiểm tra phía trước (Forward Checking)`**: Duy trì và cập nhật bảng miền giá trị $D$ của các biến chưa gán, tỉa nhánh ngay khi xuất hiện miền rỗng.
- **`[CSP] AC-3`**: Duy trì tính nhất quán cung (Arc Consistency) trên toàn bộ đồ thị ràng buộc trước và trong quá trình gán.
- **`[CSP] Tối thiểu mâu thuẫn (Min Conflicts)`**: Giải thuật sửa chữa cục bộ, liên tục chọn biến vi phạm và gán lại giá trị giúp giảm thiểu tối đa xung đột.

### 🔴 Nhóm 6: Tìm kiếm đối kháng (Adversarial Search)
- **`[Đối kháng] Minimax`**: Gán vai trò Max (tác nhân) và Min (đối thủ), tính toán quyết định tối ưu theo cây trò chơi hoàn hảo.
- **`[Đối kháng] Cắt tỉa Alpha-Beta`**: Biến thể tối ưu của Minimax, cắt tỉa các nhánh không quan trọng sử dụng hai ngưỡng $\alpha, \beta$ để giảm thời gian duyệt.
- **`[Đối kháng] Expectimax`**: Mô phỏng môi trường ngẫu nhiên (hoặc đối thủ đi ngẫu nhiên), sử dụng nút Chance (giá trị kỳ vọng) thay vì nút Min tối thiểu hóa.

---

## 3. ⚙️ Cài đặt & Chạy chương trình

Hệ thống được thiết kế tối giản, sử dụng các thư viện gốc của Python (built-in), không đòi hỏi cài đặt các dependency phức tạp.

### 📦 Yêu cầu hệ thống:
- **Python**: Phiên bản `3.10` trở lên.
- **Thư viện**: `tkinter` (thường được cài đặt sẵn kèm theo Python).

### 🚀 Lệnh khởi chạy:
Mở terminal/command prompt, di chuyển vào thư mục gốc của dự án `ai_search_lab` và thực thi:
```bash
python main.py
```

---

## 4. 🖥️ Hướng dẫn sử dụng UI

Giao diện của **AI Search Lab** được thiết kế hiện đại theo phong cách bảng điều khiển (Dashboard) chia làm 2 cụm chính: **Mô phỏng Trực quan (Trái)** và **Phân tích Thông số & Nhật ký (Phải)**.

```
+-------------------------------------------------------------------------------+
| [AI Search Lab]   [Thuật toán: Combo] [Chế độ] [Random Buttons] [Chạy] [Reset]|
+---------------------------------------+---------------------------------------+
|              [CANVAS 3x3]             | [Bảng Thông Tin Nút & Chỉ Số Khung]   |
|         Hiển thị bàn cờ & Runs        | algorithm, run, state, g, h, f, extra |
|                                       +---------------------------------------+
| [Trước (Prev)]  [Tiếp (Next)]  [Auto] | [Tab 1: Nút con / Láng giềng]         |
| [Thanh Trượt Tốc Độ (100 - 1400)]     | [Tab 2: Biên (Frontier) / Chùm]       |
|                                       | [Tab 3: Đường đi]                     |
| [Text Box: Trạng thái bắt đầu]        | [Tab 4: Nhật ký Bước]                 |
| [Text Box: Trạng thái mục tiêu]       | [Tab 5: Miền giá trị CSP (Domains)]   |
| (Gõ phím -> Auto update real-time!)   | [Tab 6: Tóm tắt Lần chạy]             |
+---------------------------------------+---------------------------------------+
```

### 🎮 Thao tác chính:
1. **Chọn thuật toán:** Truy cập danh sách dropdown ở thanh tiêu đề phía trên để chọn 1 trong 25+ thuật toán.
2. **Nhập trạng thái (Start/Goal):** 
   - Nhập trực tiếp vào ô Textbox phía dưới bên trái theo cú pháp `123/456/780` (với `0` là ô trống).
   - **🔥 Tính năng Real-time Update:** Hệ thống tự động lắng nghe sự kiện gõ phím (`<KeyRelease>`). Ngay khi bạn nhập xong một chuỗi hợp lệ, bàn cờ trên Canvas sẽ lập tức cập nhật hiển thị mà không cần bấm nút!
3. **Chế độ Ngẫu nhiên:** Sử dụng các nút *Bắt đầu Ngẫu nhiên*, *Đích Ngẫu nhiên* hoặc *Ngẫu nhiên Cả hai* để tự động sinh các thế cờ đảm bảo giải được (solvable). Hỗ trợ chuyển đổi giữa *Chế độ Đơn* (1 Run) và *Chế độ Nhiều* (2-3 Runs song song).
4. **Các nút điều khiển & Tua tốc độ:**
   - **Chạy (Run):** Bắt đầu thực thi thuật toán tìm kiếm và xây dựng bộ khung hình (step frames).
   - **Trước / Tiếp:** Chuyển dịch từng bước (step-by-step) để quan sát chi tiết sự biến đổi trạng thái.
   - **Chạy tự động (Auto):** Tự động trình chiếu các bước. Dùng thanh trượt *Tốc độ* bên dưới để điều chỉnh nhanh/chậm (được tối ưu hóa bằng kỹ thuật `itemconfig` khử chớp nháy hoàn toàn).
5. **Đọc thông số & Tab Phân tích:**
   - **Bảng thông tin trên:** Hiển thị chi tiết về nhãn lần chạy, hành động hiện tại, chi phí $g(n)$, heuristic $h(n)$, hàm tổng $f(n)$, và bộ đếm `Explored=N`.
   - **6 Tab phân tích dưới:** Chuyển đổi qua lại giữa các Tab để xem danh sách nút con, tập biên/chùm hiện tại, đường đi tìm được, nhật ký bước, bảng theo dõi miền giá trị CSP, và tóm tắt tổng thể các lần chạy.

---

## 5. 🏗️ Kiến trúc dự án

Dự án tuân thủ cấu trúc lập trình mô-đun hóa cao độ, phân tách rõ ràng giữa lớp dữ liệu chung, logic giao diện và các nhóm thuật toán cụ thể.

```
ai_search_lab/
│
├── main.py                  # Điểm khởi chạy chính của ứng dụng (Application Entry Point)
├── common.py                # Cấu trúc dữ liệu nền tảng, hàm heuristic, parser và chuẩn build_step
├── ui.py                    # Trình điều khiển giao diện Tkinter, Canvas render và quản lý Notebook tabs
│
├── uninformed_search.py     # Nhóm thuật toán Không thông tin (BFS, DFS, DLS, IDS, UCS, Bi-directional)
├── informed_search.py       # Nhóm thuật toán Có thông tin (Greedy, A*, Weighted A*, IDA*)
├── local_search.py          # Nhóm thuật toán Cục bộ (Hill Climbing, SA, Local Beam, Random Restart)
├── complex_search.py        # Nhóm thuật toán Môi trường Phức tạp (AND-OR, Belief States, Online DFS)
├── csp_search.py            # Nhóm thuật toán Hài lòng Ràng buộc (Backtracking, FC, AC-3, Min-Conflicts)
├── adversarial_search.py    # Nhóm thuật toán Đối kháng (Minimax, Alpha-Beta, Expectimax)
│
├── TASK.md                  # Tài liệu theo dõi tiến độ, danh sách tính năng và nhật ký sửa lỗi
├── chienluc.md              # Chiến lược hiển thị và bóc tách dữ liệu theo 6 nhóm thuật toán
├── trucquan.md              # Yêu cầu đặc tả trực quan hóa chuyên sâu cho từng nhóm
├── thietke_ui.md            # Mô tả chi tiết bố cục, thành phần và tương tác giao diện UI
├── step_schema.md           # Định nghĩa cấu trúc chuẩn (schema) của một đối tượng step_dict
└── README.md                # Tài liệu giới thiệu & hướng dẫn sử dụng tổng quan dự án
```

---

## 6. 🔬 Thông tin kỹ thuật

### 📐 Cách tính toán $g(n)$ và $h(n)$:
- **Chi phí bước đi $g(n)$:** Trong bài toán 8-puzzle mặc định, chi phí cho mỗi lần di chuyển ô trống (`Up`, `Down`, `Left`, `Right`) được tính đồng nhất là $1$. Do đó, $g(n)$ chính là chiều dài đường đi (số bước) từ trạng thái bắt đầu đến nút hiện tại.
- **Hàm ước lượng Heuristic $h(n)$:**
  - Hệ thống sử dụng thuật toán **Khoảng cách Manhattan (Manhattan Distance)** làm heuristic cốt lõi.
  - Công thức: $h(n) = \sum_{i=1}^{8} |x_i - x_{goal}| + |y_i - y_{goal}|$ (Tổng khoảng cách theo chiều ngang và dọc của từng ô số $1..8$ tới vị trí đích tương ứng của nó).
  - *Đặc điểm:* Khoảng cách Manhattan luôn mang tính chấp nhận được (Admissible) và nhất quán (Consistent), đảm bảo thuật toán A* luôn tìm ra đường đi ngắn nhất.

### 🎯 Chiến lược Đa mục tiêu (Multi-goal strategy):
- Trong thực tế, hệ thống cho phép người dùng nhập nhiều hơn một Trạng thái Đích (Goals) trên cùng một lần chạy.
- **Quy tắc tìm kiếm:** Một trạng thái $s$ được công nhận là đạt đích nếu $s \in Goals$.
- **Cập nhật Heuristic Đa đích:** Để tính toán $h(n)$ hợp lệ cho tập đa đích, hệ thống áp dụng kỹ thuật lấy heuristic nhỏ nhất tới mục tiêu gần nhất:
  $$h_{multi}(n) = \min_{g \in Goals} \left( h_{Manhattan}(n, g) \right)$$
  Điều này duy trì nguyên vẹn tính chất Admissible của hàm Heuristic, giúp các thuật toán Informed Search hoạt động hoàn hảo trong môi trường đa mục tiêu.

---
*Chúc bạn có những trải nghiệm khám phá và nghiên cứu Trí Tuệ Nhân Tạo tuyệt vời cùng AI Search Lab!* 🚀✨
