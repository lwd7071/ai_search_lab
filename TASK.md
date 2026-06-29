# DANH SÁCH TÁC VỤ VÀ QUẢN LÝ TIẾN ĐỘ (TASK TRACEABILITY & MANAGEMENT)

Tài liệu này tổng hợp toàn bộ hiện trạng triển khai của dự án **AI Search Lab**, đối chiếu giữa mã nguồn thực tế (`*_search.py`, `common.py`, `ui.py`) và hệ thống tài liệu quy chuẩn (`chienluc.md`, `trucquan.md`, `thietke_ui.md`, `step_schema.md`).

---

## 1. ĐÃ HOÀN THÀNH (COMPLETED IMPLEMENTATION)

Dưới đây là danh sách chi tiết các thành phần, cấu trúc và thuật toán đã được lập trình hoàn chỉnh trong mã nguồn hiện tại:

### 1.1. Core Utilities & UI Engine
- `common.py`:
  - `make_node()`: Tạo ma trận Node chuẩn chứa 10 keys bắt buộc (`name`, `state`, `parent`, `action`, `g`, `h`, `f`, `depth`, `restart`, `beam_round`).
  - `build_step()`: Chuẩn hóa 16 keys giao tiếp giữa thuật toán và giao diện.
  - `heuristic()`: Hàm tính toán khoảng cách Manhattan/Misplaced Tiles linh hoạt.
  - `display_node_for_step()`: Tiện ích xuất dữ liệu thô phục vụ in ấn.
- `ui.py`:
  - `create_widgets()`: Dựng hệ thống khung giao diện chính, chia bố cục Canvas và bảng điều khiển. Đã tăng độ rộng Combobox lên `width=52` để hiển thị trọn vẹn tên các thuật toán dài.
  - `show_step()`: Engine bóc tách dữ liệu từ `step` dict để hiển thị thông số `g`, `h`, `f`, `action`, `metrics` lên các Label.
  - `draw_multi_boards()`: Vẽ bàn cờ 8-puzzle (3x3) trực quan lên Canvas.
  - `format_children()`, `format_frontier()`, `format_log()`: Đổ dữ liệu từ dict vào các Tab Notebook tương ứng.

### 1.2. Danh sách Thuật toán đã triển khai (Search Algorithms)
- `uninformed_search.py`:
  - `build_bfs_steps()`: Duyệt theo chiều rộng (BFS) dùng Queue.
  - `build_dfs_steps()`: Duyệt theo chiều sâu (DFS) dùng Stack.
  - `build_dls_steps()`: Duyệt sâu giới hạn (DLS) với `metrics={"limit": max_depth}`.
  - `build_ids_steps()`: Duyệt sâu lặp tăng dần (IDS) với `metrics={"limit": limit}`.
  - `build_ucs_steps()`: Tìm kiếm chi phí đồng nhất (UCS) dùng Min-Heap.
  - `build_bidirectional_steps()`: Tìm kiếm hai chiều (Bidirectional Search).
- `informed_search.py`:
  - `build_greedy_steps()`: Tìm kiếm tham lam (Greedy Best-First Search).
  - `build_astar_steps()`: Tìm kiếm A* (A* Search).
  - `build_weighted_astar_steps()`: Tìm kiếm A* có trọng số (Weighted A*).
  - `build_idastar_steps()`: Tìm kiếm IDA* với `metrics={"threshold": threshold}`.
- `local_search.py`:
  - `build_simple_hill_steps()`: Leo đồi đơn giản (Simple Hill Climbing).
  - `build_steepest_hill_steps()`: Leo đồi dốc nhất (Steepest Ascent).
  - `build_stochastic_hill_steps()`: Leo đồi ngẫu nhiên (Stochastic Hill Climbing).
  - `build_simulated_annealing_steps()`: Luyện kim mô phỏng (SA) với `metrics={"T", "delta", "p", "random", "accepted"}`.
  - `build_local_beam_steps()`: Tìm kiếm chùm cục bộ (Local Beam) duy trì mảng `beam`.
  - `build_random_restart_steps()`: Leo đồi khởi động lại ngẫu nhiên (Random Restart) tạo mảng `runs=restart_log`.
- `complex_search.py`:
  - `build_andor_steps()`: Tìm kiếm cây AND-OR (AND-OR Search Tree).
  - `build_no_observation_steps()`: Tìm kiếm không quan sát (No Observation / Conformant Search).
  - `build_partial_observation_steps()`: Tìm kiếm quan sát một phần (Partial Observation / Belief State) với `metrics={"belief_size", "h_max"}`.
  - `build_online_search_steps()`: Tìm kiếm trực tuyến (Online LRTA*) với `metrics={"learned_h"}`.
- `csp_search.py`:
  - `build_csp_backtracking_steps()`: Tìm kiếm quay lui (Backtracking).
  - `build_csp_forward_checking_steps()`: Kiểm tra phía trước (Forward Checking).
  - `build_csp_min_conflicts_steps()`: Tìm kiếm mâu thuẫn tối thiểu (Min-Conflicts).
  - `build_csp_ac3_steps()`: Nhất quán cung (AC-3).
- `adversarial_search.py`:
  - `build_minimax_steps()`: Tìm kiếm Minimax với `metrics={"Minimax_Val", "Player"}`.
  - `build_alphabeta_steps()`: Cắt tỉa Alpha-Beta với `metrics={"AlphaBeta_Val", "Player"}`.
  - `build_expectimax_steps()`: Tìm kiếm Expectimax với `metrics={"Expected_Val", "Player"}`.

---

## 2. CẦN CẢI TIẾN (THIẾU ĐỒNG BỘ THEO `step_schema.md`)

Dựa trên việc so sánh kiến trúc giữa mã nguồn và tài liệu quy chuẩn, dưới đây là các công việc cần thực hiện ngay, được chia theo thứ tự ưu tiên:

### Priority 1 (Bug thực sự - Thực hiện trước):
- `[x]` **ui.py: Bổ sung đọc `explored` → hiển thị `Explored=N`**
  - *Vấn đề:* Thuật toán liên tục tạo `step["explored"] = list(...)` but `ui.py` hoàn toàn không bóc tách để hiển thị, khiến người dùng không theo dõi được bộ nhớ tiêu tốn của thuật toán.
  - *Giải pháp:* Đã bổ sung logic bóc tách `explored` và hiển thị trực tiếp lên nhãn `extra_label` trong `show_step()`.
- `[x]` **ui.py: Bổ sung đọc `runs` → Tab Tóm tắt**
  - *Vấn đề:* `local_search.py` tạo ra mảng lịch sử `runs=restart_log` trong Random Restart but `ui.py` không hiển thị nó vào Tab 5 (`Tóm tắt Lần chạy`).
  - *Giải pháp:* Đã cập nhật `show_step()` để kết hợp `last_summaries` và chi tiết `runs` vào Tab `Tóm tắt Lần chạy`.
- `[x]` **csp_search.py: Bổ sung `metrics` thay vì chỉ dùng `note`**
  - *Vấn đề:* Các thuật toán CSP hiện tại để trống trường `metrics` (`{}`) và nhét toàn bộ thông tin miền $D$, số $conflicts$, chuỗi gán biến vào `note`, khiến UI không thể hiển thị các thông số động lên bảng Card Đo lường.
  - *Giải pháp:* Đã bổ sung `metrics` chứa `assigned`, `rem`, `conflicts`, `pruned`, `arc_consistent` vào toàn bộ các hàm trong `csp_search.py`.

### Priority 2 (Enhancement - Cải tiến hiển thị):
- `[x]` **Bidirectional: Tách `fwd/bwd frontier`**
  - *Vấn đề:* Thuật toán hiện tại gộp chung mảng `frontier = list(fwd_queue) + list(bwd_queue)` khiến UI in ra chung một danh sách. Cần tách biệt rõ hàng đợi chiều Tiến và chiều Lùi (ví dụ hiển thị rõ chiều Tiến trên Canvas, chiều Lùi trong Tab Frontier theo yêu cầu trong `trucquan.md`).
  - *Giải pháp:* Đã bổ sung tham số `frontier_backward` vào `build_step` trong `common.py`, truyền `bwd_queue` riêng trong `uninformed_search.py` và cập nhật `format_frontier` trong `ui.py` để in rõ hai danh sách riêng biệt.
- `[x]` **IDA*: Hiển thị `threshold` tăng dần**
  - *Vấn đề:* Cần bổ sung tường minh nhãn thông báo chuyển ngưỡng (ví dụ `threshold hiện tại = X → tăng lên Y`) trong `note` hoặc `metrics` để nêu bật bản chất của IDA*.
  - *Giải pháp:* Đã bổ sung bước thông báo chuyển ngưỡng tường minh sau mỗi vòng lặp trong `build_idastar_steps` ở `informed_search.py`.
- `[x]` **Adversarial: `metrics["depth"] = "x/y"`**
  - *Vấn đề:* Cần bổ sung tường minh bộ đếm độ sâu của cây trò chơi vào `metrics` (VD: `depth: "1/4"`) để bám sát quy chuẩn hiển thị trong `trucquan.md`.
  - *Giải pháp:* Đã thêm trường `depth: x/y` vào `metrics` trong `build_minimax_steps`, `build_alphabeta_steps` và `build_expectimax_steps` ở `adversarial_search.py`.

---

## 3. CHƯA IMPLEMENT (MISSING FEATURES VS SPECS)

So với kế hoạch toàn diện trong các file `.md` (`trucquan.md`, `thietke_ui.md`, `chienluc.md`), hệ thống hiện tại đã hoàn tất triển khai toàn bộ các tính năng nâng cao:
- `[x]` **Highlight giao điểm trong Bidirectional Search:** Đã bổ sung cờ `is_intersection=True` vào `build_step` trong `common.py`, cập nhật `uninformed_search.py` và gán mã màu tím `#9333ea` trên Canvas trong `ui.py`.
- `[x]` **Tùy chọn cộng dồn `Explored` trong Random Restart:** Đã duy trì biến bộ nhớ tổng `cumulative_explored` trong `build_random_restart_steps` ở `local_search.py`, giúp UI tự động hiển thị số lượng duyệt cộng dồn chính xác.
- `[x]` **Hiển thị miền giá trị bị thu hẹp trong CSP (Forward Checking / AC-3):** Đã tạo thêm Tab giao diện số 6 `Miền giá trị CSP (Domains)` kèm hàm in bảng ASCII đẹp mắt `format_csp_domains` trong `ui.py`.

---

## 4. KNOWN ISSUES (BUGS & INCORRECT BEHAVIORS)

- `[x]` **Local Beam Search bị hardcode tên trong `ui.py`:**
  - *Giải pháp:* Đã truyền thẳng `frontier=beam` vào các hàm `build_step` trong `local_search.py` và loại bỏ hoàn toàn việc kiểm tra chuỗi tên hardcode trong `format_frontier` của `ui.py`.
- `[x]` **Giật lag khi render tốc độ cao trên Canvas:**
  - *Giải pháp:* Đã triển khai kỹ thuật tái sử dụng đối tượng đồ họa bằng từ điển `self.board_items` và cập nhật siêu tốc bằng `canvas.itemconfig()` thay vì xóa `delete("all")` liên tục, loại bỏ hoàn toàn hiện tượng chớp nháy (flicker).

---

## 5. LỊCH SỬ CẬP NHẬT (CHANGE LOG & FIX NOTES)

*(Mỗi khi hoàn thành một tác vụ trong danh sách trên, hệ thống sẽ đánh dấu `[x]` và cập nhật giải pháp cụ thể vào đây)*

- **[2026-06-29] Khởi tạo tài liệu TASK.md:** Tổng hợp toàn bộ hiện trạng mã nguồn, 6 tác vụ cần cải tiến (Priority 1 & 2), 3 tính năng chưa implement và 2 known issues.
- **[2026-06-29] Hoàn thành toàn bộ Priority 1 & Priority 2:**
  - Bổ sung hiển thị `Explored=N` và lịch sử `runs` vào giao diện `ui.py`.
  - Chuẩn hóa trường `metrics` cho toàn bộ các thuật toán trong `csp_search.py`.
  - Tách biệt `frontier` và `frontier_backward` cho Bidirectional Search trong `common.py`, `uninformed_search.py` và `ui.py`.
  - Thêm bước thông báo chuyển ngưỡng threshold cho IDA* trong `informed_search.py`.
  - Bổ sung theo dõi độ sâu `depth: x/y` vào `metrics` cho các thuật toán đối kháng trong `adversarial_search.py`.
- **[2026-06-29] Hoàn thành toàn bộ Missing Features & Known Issues:**
  - `ui.py`: Thêm Tab `Miền giá trị CSP (Domains)` hiển thị bảng miền $D$ thu hẹp qua từng bước.
  - `ui.py`: Khử chớp nháy (flicker) hoàn toàn trên Canvas bằng `self.board_items` và `itemconfig()`.
  - `ui.py` & `local_search.py`: Chuẩn hóa `frontier=beam`, bỏ chuỗi hardcode Local Beam.
  - `local_search.py`: Cộng dồn `Explored` counter qua các lần restart của Random Restart.
  - `uninformed_search.py` & `ui.py`: Highlight màu tím sang trọng `#9333ea` cho nút giao trong Bidirectional Search.
- **[2026-06-29] Tự động cập nhật bàn cờ theo thời gian thực (Real-time update):**
  - `ui.py`: Gắn sự kiện `<KeyRelease>` vào ô nhập liệu `start_text` và `goal_text`, tự động đồng bộ hóa hiển thị bàn cờ trên Canvas ngay khi người dùng gõ xong trạng thái hợp lệ.
