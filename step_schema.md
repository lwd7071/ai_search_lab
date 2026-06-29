# CHUẨN CẤU TRÚC DỮ LIỆU STEP DICT (STEP SCHEMA SPECIFICATION)

Tài liệu này cung cấp định nghĩa toàn diện và chuyên sâu về cấu trúc dữ liệu `step` dict được sử dụng xuyên suốt trong hệ thống **AI Search Lab**. Dữ liệu này đóng vai trò là "giao thức giao tiếp" giữa các mô-đun thuật toán tìm kiếm (`*_search.py`) và hệ thống hiển thị giao diện đồ họa (`ui.py`).

---

## 1. PHÂN TÍCH CHUYÊN SÂU: THUẬT TOÁN TẠO GÌ & UI ĐỌC GÌ

Quá trình quét và phân tích toàn bộ mã nguồn của dự án (từ `common.py`, `ui.py` đến các module thuật toán) cho thấy luồng dữ liệu 2 chiều như sau:

```mermaid
graph LR
    ALGO[Các hàm build_*_steps] -->|Gọi build_step| STEP_DICT[Step Dict Schema: 16 Keys]
    STEP_DICT -->|Bóc tách & Phân tích| UI[ui.py: show_step, format_*]
```

1. **Từ phía thuật toán (`common.py` - hàm `build_step`):**
   Mỗi bước chuyển động của thuật toán sinh ra một từ điển (dict) chứa **16 keys chính**. Trong đó, các thông tin về nút hiện tại (`expanded`), con sinh ra (`children`), biên (`frontier`), và đã duyệt (`explored`) được thu thập liên tục.
2. **Từ phía giao diện (`ui.py` - hàm `show_step` và các hàm `format_*`):**
   UI rút trích dữ liệu từ `step` dict để đổ vào 2 mảng lớn:
   - **Canvas & Info Panel:** Đọc `algorithm`, `run_label`, `start_state`, `nearest_goal`, `is_goal`, `stopped`, `metrics`, và `expanded` (để in ra tên nút, action, g, h, f).
   - **Hệ thống Tab Notebook:** Đọc `children`/`neighbors` (Tab Nút con), `frontier`/`beam` (Tab Biên/Chùm), `path` (Tab Đường đi), và `note` (Tab Nhật ký Bước).

---

## 2. ĐỊNH NGHĨA SCHEMA CHÍNH (STEP & EXPANDED NODE)

Để giải quyết triệt để sự thiếu đồng bộ, hệ thống chuẩn hóa cả ma trận `step` dict và cấu trúc con `expanded` (được sinh ra từ hàm `make_node` trong `common.py`).

### 2.1. Cấu trúc chuẩn của một Node (`expanded`, `children`, `path`, `frontier`)
Bất kỳ từ điển nào biểu diễn một Nút (Node) trong hệ thống đều **bắt buộc** phải chứa đầy đủ 10 keys dưới đây (được tự động gán qua hàm `make_node`):

| Tên Key | Phân Loại | Kiểu Dữ Liệu | Ví Dụ Giá Trị Cụ Thể | Mô Tả Dữ Liệu |
|---|---|---|---|---|
| `name` | **Bắt buộc** | `str` | `"A"`, `"S0"`, `"F12"` | Mã định danh duy nhất của nút. |
| `state` | **Bắt buộc** | `tuple` / `frozenset` | `((2, 8, 3), (1, 6, 4), (7, 0, 5))` | Bàn cờ 3x3 hiện tại của nút. |
| `parent` | **Bắt buộc** | `str` / `None` | `"S0"` hoặc `None` (nếu là Start) | Tên của nút cha sinh ra nút này. |
| `action` | **Bắt buộc** | `str` | `"Up"`, `"BẮT ĐẦU"` | Hành động được thực hiện từ nút cha để tới đây. |
| `g` | **Bắt buộc** | `int` | `1` | Chi phí tích lũy từ Start đến nút này ($g\_cost$). |
| `h` | **Bắt buộc** | `int` | `12` | Ước lượng Heuristic đến đích gần nhất. |
| `f` | **Bắt buộc** | `int` | `13` | Hàm tổng định giá $f = g + h$. |
| `depth` | **Bắt buộc** | `int` | `1` | Độ sâu của nút trong cây tìm kiếm. |
| `restart` | **Bắt buộc** | `int` | `0` (hoặc `1`, `2`...) | Nhãn số lượt khởi động lại (dùng cho Random Restart). |
| `beam_round` | **Bắt buộc** | `int` | `0` (hoặc `1`, `2`...) | Nhãn vòng lặp chùm (dùng cho Local Beam). |

### 2.2. Cấu trúc chuẩn của một Step Dict (16 Keys)
| Tên Key | Phân Loại | Kiểu Dữ Liệu | Ví Dụ Giá Trị Cụ Thể | Mô Tả Dữ Liệu |
|---|---|---|---|---|
| `algorithm` | **Bắt buộc** | `str` | `"[Có thông tin] Tìm kiếm A*"` | Tên định danh trọn vẹn của thuật toán. |
| `run_label` | **Bắt buộc** | `str` | `"Run 1"` | Nhãn phân biệt các luồng chạy song song. |
| `start_state` | **Bắt buộc** | `tuple` / `frozenset` | `((2, 8, 3), (1, 6, 4), (7, 0, 5))` | Ma trận trạng thái ban đầu của bàn cờ 3x3. |
| `nearest_goal` | **Bắt buộc** | `tuple` | `((1, 2, 3), (8, 0, 4), (7, 6, 5))` | Trạng thái đích gần nhất (theo Manhattan) với nút hiện tại. |
| `expanded` | **Bắt buộc** | `dict` | `{"name": "A", "state": (...), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12...}` | Cấu trúc dữ liệu chuẩn của nút đang được duyệt chính. |
| `children` | **Bắt buộc** | `list[dict]` | `[{"name": "B", ...}, {"name": "C", ...}]` | Danh sách các nút con hợp lệ sinh ra từ `expanded`. |
| `neighbors` | **Bắt buộc** | `list[dict]` | `[{"source": "A", "action": "Up", "h": 3, "status": "đã kiểm tra"}]` | Danh sách láng giềng (thường dùng trong Local Search để đánh giá trạng thái chuyển). |
| `frontier` | **Bắt buộc** | `list[dict]` | `[{"name": "D", "f": 4...}, {"name": "E", "f": 5...}]` | Danh sách các nút đang chờ duyệt trong hàng đợi (Queue / Min-Heap). |
| `explored` | **Bắt buộc** | `list[tuple]` / `list[dict]` | `[((2,8,3)...), ((1,2,3)...)]` | Tập hợp các trạng thái hoặc các nút đã duyệt qua. |
| `path` | **Bắt buộc** | `list[dict]` | `[{"name": "S0"...}, {"name": "S1"...}]` | Chuỗi các nút cấu thành đường đi từ Start đến `expanded`. |
| `note` | **Bắt buộc** | `str` | `"f(5) > threshold(4). Cắt tỉa."` | Dòng thông điệp tường thuật nguyên nhân, lý do chọn/tỉa nút. |
| `is_goal` | **Bắt buộc** | `bool` | `True` hoặc `False` | Cờ báo hiệu trạng thái hiện tại đã khớp với Đích. |
| `stopped` | **Bắt buộc** | `bool` | `True` hoặc `False` | Cờ báo hiệu thuật toán dừng (do đạt đích, bế tắc hoặc hết Max Steps). |
| `metrics` | **Bắt buộc** | `dict` | `{"T": 9.5, "delta": -2, "p": 1.0}` | Từ điển lưu trữ các chỉ số đo lường đặc trưng theo từng thuật toán. |
| `beam` | *Tùy chọn* | `list[dict]` | `[{"name": "B1"...}, {"name": "B2"...}]` | Danh sách các nút đang duy trì trong chùm (dùng riêng cho Local Beam). |
| `runs` | *Tùy chọn* | `list[str]` | `["Khởi động lại #1: bắt đầu...", "Khởi động lại #1: kẹt..."]` | Nhật ký ghi nhận các mốc khởi động lại (dùng cho Random Restart). |

---

## 3. CÁC KEY ĐẶC TRƯNG THEO TỪNG NHÓM THUẬT TOÁN

Mỗi nhóm thuật toán khai thác trường `metrics` và các key tùy chọn để phơi bày bản chất toán học riêng biệt:

```mermaid
graph TD
    METRICS[Trường 'metrics' & Key đặc trưng] --> M_INF[Informed / Uninformed: limit, threshold]
    METRICS --> M_LOC[Local Search: T, delta, p, random, beam, runs]
    METRICS --> M_CMP[Complex Env: belief_size, h_max, learned_h]
    METRICS --> M_ADV[Adversarial: Minimax_Val, AlphaBeta_Val, Expected_Val, Player, depth]
```

### 1. Nhóm Uninformed / Informed Search
- **Key đặc trưng trong `metrics`:**
  - `limit`: `int` (Giới hạn độ sâu hiện tại, dùng trong DLS và IDS).
  - `threshold`: `int` (Ngưỡng cắt tỉa chi phí hiện tại, dùng trong IDA*).
- **Trường hợp Bidirectional Search:** Không có key riêng trong dict, thuật toán gộp chung mảng bằng `frontier = list(fwd_queue) + list(bwd_queue)` và `explored = list(fwd_explored) + list(bwd_explored)`.

### 2. Nhóm Local Search
- **Key đặc trưng trong `metrics` (Luyện kim mô phỏng - SA):**
  - `T`: `float` (Nhiệt độ hiện tại).
  - `delta`: `int` (Biến thiên $\Delta E = h_{next} - h_{curr}$).
  - `p`: `float` (Xác suất chấp nhận $P = e^{-\Delta E / T}$).
  - `random`: `float` (Giá trị ngẫu nhiên quay số từ $0.0 \rightarrow 1.0$).
  - `accepted`: `bool` (Kết luận `True`/`False`).
- **Key đặc trưng gốc (Beam & Restart):**
  - `beam`: `list` (Danh sách $k=3$ nút trong chùm).
  - `runs`: `list` (Chuỗi log lịch sử các lần khởi động lại).

### 3. Nhóm CSP Search
- **Đặc trưng:** Nhóm CSP hiện tại để trống trường `metrics` (`{}`). Toàn bộ thông số toán học được tổng hợp thẳng vào trường `note`.
- **Ví dụ chuỗi `note` chứa thông số:**
  - `Backtracking`: `"A: ['Up', 'Left']"` (Chuỗi gán biến).
  - `Forward Checking`: `"A: ['Up'] | h=5, rem=3 (ĐÃ TỈA)"`.
  - `Min-Conflicts`: `"Lặp 12: xung đột=4"`.
  - `AC-3`: `"Gán: ['Up'] | D=UDLR/UDL/UDLR..."` (Mô tả miền $D$).

### 4. Nhóm Complex Environments
- **Key đặc trưng trong `metrics`:**
  - `belief_size`: `int` (Số lượng trạng thái khả dĩ nằm trong tập Belief hiện tại).
  - `h_max`: `int` (Heuristic lớn nhất trong tất cả các trạng thái belief).
  - `learned_h`: `int` (Giá trị Heuristic $H$ được học và cập nhật trong Online LRTA*).

### 5. Nhóm Adversarial Search
- **Key đặc trưng trong `metrics`:**
  - `Player`: `str` (`"MAX (Tác tử)"`, `"MIN (Đối thủ)"`, hoặc `"CHANCE (Môi trường)"`).
  - `Minimax_Val` / `AlphaBeta_Val` / `Expected_Val`: `float` hoặc `int` (Giá trị định giá của cây trò chơi).
  - **`depth`:** `str` (`"1/4"` hoặc `"2/2"` - Thể hiện tường minh mốc độ sâu đệ quy trong cây trò chơi).

---

## 4. PHÂN TÍCH SỰ KHÔNG NHẤT QUÁN (INCONSISTENCY ANALYSIS)

Việc đối chiếu giữa mã nguồn sinh dữ liệu (`*_search.py`) và mã nguồn hiển thị (`ui.py`) đã bộc lộ **5 điểm không nhất quán quan trọng** cần lưu ý để tối ưu hóa trong các đợt nâng cấp tới:

```
+-------------------------------------------------------------------------------+
|                      BẢNG PHÂN TÍCH TRẠNG THÁI KHÔNG NHẤT QUÁN                |
|                                                                               |
|  [Thuật toán sinh ra]                    [UI ui.py xử lý]                     |
|  1. step["explored"] = list(...)     ==> ❌ Không có dòng code nào đọc!       |
|  2. step["runs"] = restart_log       ==> ❌ Bị bỏ rơi hoàn toàn trong UI!     |
|  3. Bidirectional: Gộp chung fwd+bwd ==> ⚠️ UI in ra chung 1 danh sách Frontier|
|  4. Local Beam: Dùng step["beam"]    ==> ⚠️ UI phải dùng lệnh if hardcode tên  |
|  5. CSP: Nhét miền D/conflicts vào note=> ⚠️ UI không trích xuất được vào Card  |
+-------------------------------------------------------------------------------+
```

### 1. Key `explored` (Tập các nút/trạng thái đã duyệt)
- **Thuật toán tạo ra:** Mọi thuật toán (BFS, DFS, UCS, A*, No Obs...) đều liên tục duy trì tập `explored` và truyền vào `build_step(..., explored=list(explored), ...)`.
- **UI không đọc:** Trong `ui.py`, **không có bất kỳ một dòng code nào** truy xuất `step["explored"]`. Giao diện hiện tại chỉ hiển thị mảng `frontier`, `children`, `path`, và `metrics`. Điều này giải thích vì sao người dùng từng phản ánh *"Uninformed — thiếu số node đã explored... Cần thêm Explored = N để thấy rõ bộ nhớ tiêu tốn"*.

### 2. Key `runs` (Nhật ký khởi động lại của Random Restart)
- **Thuật toán tạo ra:** Trong `local_search.py` (`build_random_restart_steps`), thuật toán tạo ra mảng `restart_log` chứa lịch sử các đợt khởi động lại và nạp vào `build_step(..., runs=restart_log, ...)`.
- **UI không đọc:** Trong `ui.py`, không có hàm nào (kể cả `format_log` hay `show_step`) đọc `step["runs"]`. UI chỉ hiển thị trường `step["note"]`, khiến toàn bộ dữ liệu lịch sử chi tiết `runs` bị bỏ lãng phí.

### 3. Key `frontier_backward` vs `frontier` trong Bidirectional Search
- **Kỳ vọng kiến trúc:** Người dùng kỳ vọng Bidirectional có key riêng `frontier_backward` và `frontier_forward` để dễ tách biệt 2 luồng.
- **Thực tế triển khai:** `uninformed_search.py` không tạo key riêng mà gộp chung 2 mảng: `frontier = list(fwd_queue) + list(bwd_queue)`. Do đó, hàm `format_frontier` trong `ui.py` hiện tại chỉ in ra chung một danh sách dưới tiêu đề `Tập biên (Frontier):` mà chưa tách bạch được 2 hàng đợi Tiến/Lùi.

### 4. Trường hợp Local Beam Search (Key `beam` vs `frontier`)
- **Thuật toán tạo ra:** `local_search.py` truyền đồng thời `beam=beam` (danh sách $k=3$ nút trong chùm) và `frontier=next_beam`.
- **UI xử lý:** Trong `ui.py` (`format_frontier`), hệ thống phải dùng một câu lệnh `if` kiểm tra chuỗi hardcode: `if step.get("algorithm") == "[Cục bộ] Tìm kiếm chùm cục bộ (Local Beam)"` để quyết định đọc key `beam` thay vì `frontier`. Lẽ ra, để nhất quán, danh sách chùm nên được chuẩn hóa nạp thẳng vào `frontier` hoặc quản lý qua `metrics`.

### 5. Việc phân bổ dữ liệu giữa `metrics` và `note` (CSP vs Adversarial)
- **Thuật toán CSP:** Không nạp gì vào `metrics` (để trống `{}`), mà nhét toàn bộ các thông số quan trọng (chuỗi gán biến, miền $D$, số mâu thuẫn $conflicts$) vào mảng chuỗi `note`.
- **Thuật toán Adversarial:** Lại làm rất chuẩn chỉ khi vừa nạp thông số vào `metrics` (`Minimax_Val`, `Player`) để hiển thị lên bảng điều khiển Card bên ngoài, vừa ghi tường thuật vào `note`.

---

## 5. BẢNG TỔNG HỢP VÀ VÍ DỤ CODE PYTHON CHO TỪNG NHÓM

Để các lập trình viên và AI dễ hình dung, dưới đây là các đoạn code Python mô phỏng chính xác cách khởi tạo `step` dict cho từng nhóm thuật toán tiêu biểu trong thực tế:

```python
# 1. MÔ PHỎNG CODE TẠO STEP CHO NHÓM UNINFORMED / INFORMED (VD: IDA*)
step_idastar = {
    "algorithm": "[Có thông tin] Tìm kiếm IDA*",
    "run_label": "Run 1",
    "start_state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)),
    "nearest_goal": ((1, 2, 3), (8, 0, 4), (7, 6, 5)),
    "expanded": {"name": "A", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0},
    "children": [{"name": "B", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "A", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}],
    "neighbors": [{"name": "B", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "A", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}],
    "frontier": [{"name": "B", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "A", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}],
    "explored": [((2, 8, 3), (1, 6, 4), (7, 0, 5))],
    "path": [{"name": "A", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0}],
    "beam": [],
    "runs": [],
    "note": "Duyệt trong ngưỡng threshold=12. f=12.",
    "is_goal": False,
    "stopped": False,
    "metrics": {"threshold": 12}
}

# 2. MÔ PHỎNG CODE TẠO STEP CHO BIDIRECTIONAL SEARCH (HIỆN TẠI GỘP CHUNG BWD + FWD)
step_bidirectional = {
    "algorithm": "[Không thông tin] Tìm kiếm hai chiều",
    "run_label": "Run 1",
    "start_state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)),
    "nearest_goal": ((1, 2, 3), (8, 0, 4), (7, 6, 5)),
    "expanded": {"name": "F0", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0},
    "children": [{"name": "F1", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "F0", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}],
    "neighbors": [{"name": "F1", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "F0", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}],
    # frontier gộp chung danh sách hàng đợi fwd_queue và bwd_queue
    "frontier": [
        {"name": "F1", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "F0", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0},
        {"name": "B0", "state": ((1, 2, 3), (8, 0, 4), (7, 6, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 0, "f": 0, "depth": 0, "restart": 0, "beam_round": 0}
    ],
    "explored": [
        {"name": "F0", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0},
        {"name": "B0", "state": ((1, 2, 3), (8, 0, 4), (7, 6, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 0, "f": 0, "depth": 0, "restart": 0, "beam_round": 0}
    ],
    "path": [{"name": "F0", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0}],
    "beam": [],
    "runs": [],
    "note": "Bước tiến: duyệt F0 từ Bắt đầu.",
    "is_goal": False,
    "stopped": False,
    "metrics": {}
}

# 3. MÔ PHỎNG CODE TẠO STEP CHO NHÓM LOCAL SEARCH (VD: SIMULATED ANNEALING)
step_sa = {
    "algorithm": "[Cục bộ] Luyện kim mô phỏng (Simulated Annealing)",
    "run_label": "Run 1",
    "start_state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)),
    "nearest_goal": ((1, 2, 3), (8, 0, 4), (7, 6, 5)),
    "expanded": {"name": "A", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0},
    "children": [{"name": "B", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "A", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}],
    "neighbors": [{"source": "A", "action": "Up", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "h": 11, "status": "chosen accepted"}],
    "frontier": [],
    "explored": [],
    "path": [{"name": "A", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0}],
    "beam": [],
    "runs": [],
    "note": "T=10.0000, delta=-1, p=1.0000, random=0.4521. Chấp nhận láng giềng.",
    "is_goal": False,
    "stopped": False,
    "metrics": {"T": 10.0, "delta": -1, "p": 1.0, "random": 0.4521, "accepted": True}
}

# 4. MÔ PHỎNG CODE TẠO STEP CHO NHÓM CSP (VD: AC-3)
step_ac3 = {
    "algorithm": "[CSP] AC-3",
    "run_label": "Run 1",
    "start_state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)),
    "nearest_goal": ((1, 2, 3), (8, 0, 4), (7, 6, 5)),
    "expanded": {"name": "S1", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "S0", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0},
    "children": [],
    "neighbors": [],
    "frontier": [],
    "explored": [],
    "path": [
        {"name": "S0", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0},
        {"name": "S1", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "S0", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}
    ],
    "beam": [],
    "runs": [],
    "note": "Gán: ['Up'] | D=UDLR/UDL/UDLR/UDLR/UDLR/UDLR/UDLR/UDLR/UDLR/UDLR/UDLR/UDLR/UDLR/UDLR/UDLR",
    "is_goal": False,
    "stopped": False,
    "metrics": {}
}

# 5. MÔ PHỎNG CODE TẠO STEP CHO NHÓM COMPLEX ENV (VD: BELIEF STATE / PARTIAL OBS)
step_partial_obs = {
    "algorithm": "[Môi trường phức tạp] Tìm kiếm quan sát một phần",
    "run_label": "Run 1",
    "start_state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)),
    "nearest_goal": ((1, 2, 3), (8, 0, 4), (7, 6, 5)),
    "expanded": {"name": "A", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0, "belief_size": 15},
    "children": [{"name": "B", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "A", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0, "belief_size": 4}],
    "neighbors": [{"name": "B", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "A", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0, "belief_size": 4}],
    "frontier": [{"name": "B", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "A", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0, "belief_size": 4}],
    "explored": [],
    "path": [{"name": "A", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0, "belief_size": 15}],
    "beam": [],
    "runs": [],
    "note": "Cỡ belief=4 (sau khi tỉa theo quan sát), h_max=12. Quan sát=((1, 1, 0), (0, 1, 8), (1, 0, 1), (1, 2, 4), (2, 1, 0))",
    "is_goal": False,
    "stopped": False,
    "metrics": {"belief_size": 4, "h_max": 12}
}

# 6. MÔ PHỎNG CODE TẠO STEP CHO NHÓM ADVERSARIAL (VD: ALPHA-BETA CÓ DEPTH COUNTER)
step_alphabeta = {
    "algorithm": "[Đối kháng] Cắt tỉa Alpha-Beta",
    "run_label": "Run 1",
    "start_state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)),
    "nearest_goal": ((1, 2, 3), (8, 0, 4), (7, 6, 5)),
    "expanded": {"name": "S0", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0},
    "children": [{"name": "S1", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "S0", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}],
    "neighbors": [{"name": "S1", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "S0", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}],
    "frontier": [],
    "explored": [],
    "path": [
        {"name": "S0", "state": ((2, 8, 3), (1, 6, 4), (7, 0, 5)), "parent": None, "action": "BẮT ĐẦU", "g": 0, "h": 12, "f": 12, "depth": 0, "restart": 0, "beam_round": 0},
        {"name": "S1", "state": ((2, 8, 3), (1, 0, 4), (7, 6, 5)), "parent": "S0", "action": "Up", "g": 1, "h": 11, "f": 12, "depth": 1, "restart": 0, "beam_round": 0}
    ],
    "beam": [],
    "runs": [],
    "note": "Lượt 0 (MAX (Tác tử)): Giá trị Alpha-Beta=-11. Nước đi=Up.",
    "is_goal": False,
    "stopped": False,
    # Đã bổ sung key depth: "1/4" minh họa chuẩn cho kế hoạch nâng cấp bộ đếm tầng
    "metrics": {"AlphaBeta_Val": -11, "Player": "MAX (Tác tử)", "depth": "1/4"}
}
```

---

## 6. ĐỀ XUẤT HƯỚNG NÂNG CẤP ĐỒNG BỘ (NEXT STEPS)

Dựa trên các phân tích bất đồng bộ trên, để hệ thống đạt sự hoàn hảo tuyệt đối giữa thuật toán và UI, chúng ta đề xuất 4 bước cải tiến cụ thể cho giai đoạn tiếp theo:
1. **Bổ sung hiển thị `Explored = N` vào `ui.py`:** Sửa hàm `show_step` để trích xuất `len(actual_step.get("explored", []))` và hiển thị bên cạnh chỉ số Frontier trên khung `extra_label` / `metrics`.
2. **Khai thác nhật ký `runs` trong Random Restart:** Bổ sung logic vào `format_log` hoặc Tab 5 (`Tóm tắt Lần chạy`) để in ra danh sách `actual_step.get("runs", [])`, giúp người dùng theo dõi được các mốc restart trước đó.
3. **Chuẩn hóa `metrics` cho nhóm CSP:** Thay vì nhét toàn bộ chuỗi vào `note`, các hàm CSP nên bổ sung `metrics={"conflicts": conflicts}` hoặc `metrics={"domain_size": len(D)}` để UI có thể hiển thị thông số động trực tiếp lên bảng Card bên dưới Canvas.
4. **Chuẩn hóa `depth` cho nhóm Adversarial:** Trong các file `adversarial_search.py`, bổ sung tường minh cặp `depth: f"{current['depth']}/{max_depth}"` vào trường `metrics` để UI bóc tách chính xác lên Card Đo lường.
