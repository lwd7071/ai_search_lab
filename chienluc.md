# CHIẾN LƯỢC TỔNG QUAN VÀ CHI TIẾT CÁC THUẬT TOÁN TÌM KIẾM (AI SEARCH LAB)

Tài liệu này tổng hợp toàn bộ triết lý thiết kế, cách thức biểu diễn dữ liệu và giải thích chuyên sâu về các thuật toán tìm kiếm được triển khai trong hệ thống **AI Search Lab** (áp dụng trên bài toán 8-puzzle).

---

## 1. PHÂN TÍCH CHUNG VỀ BÀI TOÁN VÀ BỘ MÁY TÌM KIẾM

### Cách biểu diễn trạng thái (State Representation)
- **Môi trường thông thường (Single State):** Mỗi trạng thái của bàn cờ 8-puzzle được biểu diễn dưới dạng một `tuple` 2 chiều (3x3), trong đó ô trống được gán giá trị `0`. 
  - *Ví dụ:* `((1, 2, 3), (4, 5, 6), (7, 8, 0))` (tương ứng chuỗi rút gọn `123/456/780`).
  - *Lý do:* Sử dụng `tuple` bất biến (immutable) cho phép băm (hash) trạng thái để lưu trữ vào các cấu trúc dữ liệu như `set` hoặc `dict` (dùng cho tập `explored` hoặc bảng `best_cost`) nhằm kiểm tra chu trình và trạng thái trùng lặp với thời gian $O(1)$.
- **Môi trường không quan sát / quan sát một phần (Belief State):** Trạng thái được biểu diễn dưới dạng `frozenset` chứa nhiều tuple 3x3 khả dĩ cùng lúc, đại diện cho tất cả các thế cờ mà tác tử tin rằng mình có thể đang đứng.

### Cách tính g(n) (Chi phí đường đi)
- $g(n)$ là chi phí tích lũy từ trạng thái xuất phát (`start`) đến nút hiện tại $n$. 
- Trong bài toán 8-puzzle, mỗi bước di chuyển hợp lệ của ô trống `0` (lên, xuống, trái, phải) đều có chi phí tuyệt đối bằng `1`. 
- Công thức truy hồi: $g(child) = g(parent) + 1$.

### Cách tính h(n) (Hàm heuristic)
- Hệ thống sử dụng khoảng cách **Manhattan (Manhattan Distance)**: Tính tổng khoảng cách theo chiều dọc và chiều ngang từ vị trí hiện tại của từng ô số (từ 1 đến 8) tới vị trí đích tương ứng của ô đó.
- **Tại sao dùng Manhattan mà không dùng Misplaced Tiles (Số ô sai vị trí)?**
  - *Tính chấp nhận được (Admissibility):* Cả hai đều không bao giờ đánh giá cao hơn chi phí thực tế để đến đích.
  - *Tính trùm (Dominance):* Với mọi trạng thái $n$, $h_{Manhattan}(n) \ge h_{Misplaced}(n)$. Nhờ giá trị heuristic bám sát chi phí thực tế hơn, heuristic Manhattan giúp các thuật toán (như A*) cắt tỉa không gian tìm kiếm mạnh mẽ hơn, giảm đột phá số lượng nút cần mở rộng (expand) so với Misplaced Tiles.

### Cách sinh neighbor / expand node
- Thuật toán tìm tọa độ `(row, col)` của ô trống `0`.
- Thử nghiệm 4 hành động dịch chuyển từ tập `MOVES = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}`.
- Kiểm tra tính hợp lệ của tọa độ mới (`0 <= next_row < 3` và `0 <= next_col < 3`).
- Hoán đổi vị trí ô `0` và ô đích để tạo ra một `tuple` trạng thái con mới.

### Điều kiện dừng (Goal Test)
- Kiểm tra xem trạng thái hiện tại (hoặc toàn bộ các trạng thái trong tập Belief) có nằm trong tập hợp các trạng thái mục tiêu (`goals`) hay không. Hoặc dừng khi đạt giới hạn số nút `MAX_EXPAND` (mặc định 5000) / bế tắc.

---

## 2. PHÂN NHÓM VÀ GIẢI THÍCH CHI TIẾT TỪNG THUẬT TOÁN

### NHÓM 1: UNINFORMED SEARCH (TÌM KIẾM KHÔNG THÔNG TIN)

```mermaid
graph TD
    UI[Uninformed Search] --> BFS[BFS: Hàng đợi FIFO]
    UI --> DFS[DFS: Ngăn xếp LIFO]
    UI --> DLS[DLS: DFS giới hạn độ sâu]
    UI --> IDS[IDS: DLS tăng dần giới hạn]
    UI --> UCS[UCS: Min-Heap theo g]
    UI --> BI[Bi-directional: 2 chiều đồng thời]
```

#### 1. [Không thông tin] BFS (Breadth-First Search)
- **Cấu trúc dữ liệu chính:** `collections.deque`, hoạt động như một hàng đợi FIFO (First-In-First-Out).
- **Cách sinh neighbor / expand:** Lấy nút cũ nhất từ đầu hàng đợi. Sinh các láng giềng hợp lệ, bỏ qua các trạng thái đã nằm trong tập `explored` hoặc `in_frontier`.
- **Điều kiện dừng:** Trạng thái của nút hiện tại thuộc tập `goals` (kiểm tra ngay khi duyệt).
- **Điểm khác biệt:** Duyệt cạn theo từng tầng. Đảm bảo tìm được đường đi ngắn nhất (ít bước nhất) trong không gian có trọng số đều, nhưng nhược điểm là tốn bộ nhớ theo hàm mũ $O(b^d)$.

#### 2. [Không thông tin] DFS (Depth-First Search)
- **Cấu trúc dữ liệu chính:** Ngăn xếp (Stack) sử dụng `list`, hoạt động theo cơ chế LIFO (Last-In-First-Out).
- **Cách sinh neighbor / expand:** Pop nút mới nhất từ đỉnh stack. Sinh con và đẩy vào stack theo thứ tự đảo ngược (để đảm bảo thứ tự duyệt chuẩn khi pop). Bỏ qua các nút đã có trong `explored`.
- **Điều kiện dừng:** Trạng thái thuộc tập `goals` hoặc chạm ngưỡng độ sâu tối đa `MAX_DEPTH` (35).
- **Điểm khác biệt:** Bộ nhớ cực kỳ khiêm tốn $O(b \times m)$ do chỉ lưu trữ nhánh đang duyệt. Tuy nhiên, không đảm bảo tìm được đường đi ngắn nhất và dễ đi sâu vào các nhánh vô ích.

#### 3. [Không thông tin] Tìm kiếm sâu hạn chế (DLS - Depth-Limited Search)
- **Cấu trúc dữ liệu chính:** Ngăn xếp (Stack) tương tự DFS.
- **Cách sinh neighbor / expand:** Tương tự DFS nhưng kiểm tra nghiêm ngặt điều kiện `current["depth"] < max_depth` (mặc định `max_depth = 12`). Nếu đạt mốc này, nút đó sẽ không sinh thêm con.
- **Điều kiện dừng:** Chạm đích hoặc tất cả các nhánh đều chạm giới hạn độ sâu.
- **Điểm khác biệt:** Khắc phục tình trạng DFS bị kẹt trong nhánh sâu vô hạn, nhưng có rủi ro không tìm thấy giải pháp nếu đích nằm sâu hơn giới hạn `12`.

#### 4. [Không thông tin] Sâu dần (IDS - Iterative Deepening Search)
- **Cấu trúc dữ liệu chính:** Vòng lặp ngoài quản lý `limit` (từ 0 đến `MAX_DEPTH`). Bên trong gọi thuật toán DLS với `max_depth = limit`.
- **Cách sinh neighbor / expand:** Tái chạy DLS từ đầu với mốc giới hạn tăng dần.
- **Điều kiện dừng:** Một trong các lần chạy DLS chạm đích hoặc chạm mốc giới hạn tổng `MAX_EXPAND`.
- **Điểm khác biệt:** Là sự kết hợp hoàn hảo giữa tính tối ưu của BFS (chắc chắn tìm được đường ngắn nhất) và chi phí bộ nhớ thấp của DFS. Tuy duyệt lại các nút ở tầng trên nhiều lần nhưng tổng thời gian duyệt tiệm cận BFS.

#### 5. [Không thông tin] Chi phí đồng nhất (UCS - Uniform Cost Search)
- **Cấu trúc dữ liệu chính:** Hàng đợi ưu tiên (Min-Heap) thông qua `heapq`. Bộ ba lưu trữ dạng `(g, tie_counter, node)`. Bảng băm `best_cost`.
- **Cách sinh neighbor / expand:** Sinh con, tính `g_new = g_curr + 1`. Nếu láng giềng chưa từng xuất hiện hoặc tìm được đường mới có `g` nhỏ hơn `best_cost[new_state]`, cập nhật và đẩy vào Heap.
- **Điều kiện dừng:** Nút pop ra từ Min-Heap thuộc tập `goals`.
- **Điểm khác biệt:** Tối ưu hóa hoàn toàn theo chi phí $g(n)$. Với bài toán 8-puzzle (chi phí bước = 1), UCS hoạt động tương tự BFS nhưng quản lý chu trình chặt chẽ hơn qua bảng `best_cost`.

#### 6. [Không thông tin] Tìm kiếm hai chiều (Bidirectional Search)
- **Cấu trúc dữ liệu chính:** Hai hàng đợi FIFO (`deque`), hai bảng `explored` và `parents` tách biệt cho chiều Tiến (từ Start) và chiều Lùi (từ Goals).
- **Cách sinh neighbor / expand:** Luân phiên mở rộng một nút ở hàng đợi Tiến và một nút ở hàng đợi Lùi. 
- **Điều kiện dừng:** Trạng thái pop ra ở chiều này đã tồn tại trong tập `explored` của chiều kia (giao nhau). Đường đi được nối từ 2 phía.
- **Điểm khác biệt:** Giảm đột phá độ phức tạp từ $O(b^d)$ xuống $O(b^{d/2})$, tăng tốc độ tìm kiếm một cách vượt trội.

---

### NHÓM 2: INFORMED SEARCH (TÌM KIẾM CÓ THÔNG TIN)

```mermaid
graph TD
    INS[Informed Search] --> GR[Greedy: ưu tiên h]
    INS --> ASTAR[A*: ưu tiên f = g + h]
    INS --> WASTAR[Weighted A*: f = g + w*h]
    INS --> IDASTAR[IDA*: DFS theo ngưỡng f]
```

#### 1. [Có thông tin] Tìm kiếm tham lam (Greedy Best-First Search)
- **Cấu trúc dữ liệu chính:** Min-Heap (`heapq`) với khóa ưu tiên là $h(n)$.
- **Cách sinh neighbor / expand:** Sinh láng giềng, đánh giá khoảng cách Manhattan $h(n)$ tới đích, đẩy vào Min-Heap.
- **Điều kiện dừng:** Nút pop ra từ Min-Heap thuộc tập `goals`.
- **Điểm khác biệt:** Bỏ qua hoàn toàn chi phí đã đi $g(n)$, chỉ tập trung chọn nút trông có vẻ gần đích nhất. Tốc độ tìm kiếm rất nhanh nhưng dễ bị kẹt ở hẻm cụt cục bộ và không đảm bảo tối ưu.

#### 2. [Có thông tin] Tìm kiếm A*
- **Cấu trúc dữ liệu chính:** Min-Heap (`heapq`) với khóa ưu tiên $f(n) = g(n) + h(n)$. Bảng `best_cost`.
- **Cách sinh neighbor / expand:** Sinh con, tính $g_{new}$, tính $h(n)$, tổng hợp $f(n)$. Đẩy vào Heap nếu $f(n)$ tốt hơn chi phí cũ trong `best_cost`.
- **Điều kiện dừng:** Nút pop ra từ Min-Heap thuộc tập `goals`.
- **Điểm khác biệt:** Cân bằng hoàn hảo giữa chi phí thực tế $g(n)$ và ước lượng tương lai $h(n)$. Do Manhattan là admissible và consistent, A* đảm bảo tìm được đường đi tối ưu với số nút mở rộng ít nhất có thể.

#### 3. [Có thông tin] Tìm kiếm A* có trọng số (Weighted A*)
- **Cấu trúc dữ liệu chính:** Min-Heap (`heapq`) với khóa ưu tiên $f(n) = g(n) + w \times h(n)$ (mặc định $w = 2.0$).
- **Cách sinh neighbor / expand:** Tương tự A* nhưng nhân trọng số $w$ vào thành phần heuristic.
- **Điều kiện dừng:** Nút pop ra từ Min-Heap thuộc tập `goals`.
- **Điểm khác biệt:** Thiên vị tính heuristic hơn để "xộc thẳng" tới đích nhanh hơn (lai giữa A* và Greedy). Trao đổi tính tối ưu tuyệt đối để lấy tốc độ vượt trội (nghiệm tìm được bị giới hạn trong khoảng $w \times \text{optimal}$).

#### 4. [Có thông tin] Tìm kiếm IDA* (Iterative Deepening A*)
- **Cấu trúc dữ liệu chính:** Vòng lặp ngoài quản lý ngưỡng `threshold` (khởi tạo bằng $f(start)$). Vòng trong dùng Ngăn xếp (Stack) chạy DFS.
- **Cách sinh neighbor / expand:** Duyệt DFS truyền thống, nhưng ngay khi gặp nút có $f(n) > threshold$, lập tức cắt tỉa (prune) nhánh đó và ghi nhận giá trị vượt ngưỡng nhỏ nhất (`min_exceeded`).
- **Điều kiện dừng:** Tìm thấy đích trong vòng DFS hiện tại, hoặc không còn nút nào vượt ngưỡng (vô nghiệm).
- **Điểm khác biệt:** Sử dụng bộ nhớ $O(b \times d)$ cực kỳ tiết kiệm của DFS nhưng giữ nguyên được đặc tính tìm giải pháp tối ưu của A*. Ngưỡng mới cho vòng sau chính là giá trị $f(n)$ vượt ngưỡng nhỏ nhất của vòng trước.

---

### NHÓM 3: LOCAL SEARCH (TÌM KIẾM CỤC BỘ)

```mermaid
graph TD
    LOC[Local Search] --> SHC[Leo đồi đơn giản: chọn con tốt hơn đầu tiên]
    LOC --> STHC[Leo đồi dốc nhất: chọn con tốt nhất]
    LOC --> STOC[Leo đồi ngẫu nhiên: chọn ngẫu nhiên con tốt hơn]
    LOC --> SA[Luyện kim mô phỏng: dùng nhiệt độ T]
    LOC --> BEAM[Tìm kiếm chùm: giữ k nút tốt nhất]
    LOC --> RR[Khởi động lại ngẫu nhiên: restart khi kẹt]
```

#### 1. [Cục bộ] Leo đồi đơn giản (Simple Hill Climbing)
- **Cấu trúc dữ liệu chính:** Biến `current` lưu nút hiện tại.
- **Cách sinh neighbor / expand:** Sinh láng giềng và kiểm tra lần lượt theo thứ tự xuất hiện.
- **Điều kiện dừng:** Chạm đích, đạt mốc `max_steps` (200), hoặc không tìm được láng giềng nào có $h < h_{current}$ (kẹt ở cực đại cục bộ).
- **Điểm khác biệt:** Chọn **láng giềng đầu tiên** có $h(n)$ tốt hơn để đi tiếp, bỏ qua việc đánh giá các láng giềng còn lại.

#### 2. [Cục bộ] Leo đồi dốc nhất (Steepest-Ascent Hill Climbing)
- **Cấu trúc dữ liệu chính:** Biến `current` lưu nút hiện tại.
- **Cách sinh neighbor / expand:** Sinh toàn bộ láng giềng hợp lệ, đánh giá $h(n)$ cho tất cả.
- **Điều kiện dừng:** Chạm đích, hết `max_steps`, hoặc không có láng giềng nào tốt hơn.
- **Điểm khác biệt:** Đánh giá toàn diện và chọn láng giềng **tốt nhất (dốc nhất)** có $h(n)$ nhỏ nhất.

#### 3. [Cục bộ] Leo đồi ngẫu nhiên (Stochastic Hill Climbing)
- **Cấu trúc dữ liệu chính:** Biến `current` và bộ sinh ngẫu nhiên `rng`.
- **Cách sinh neighbor / expand:** Sinh toàn bộ láng giềng, lọc ra danh sách `candidates` gồm các láng giềng tốt hơn hiện tại.
- **Điều kiện dừng:** Chạm đích, hết `max_steps`, hoặc danh sách candidates rỗng.
- **Điểm khác biệt:** Thay vì chọn nút tốt nhất hay nút đầu tiên, thuật toán **chọn ngẫu nhiên** một nút trong tập hợp các nút tốt hơn. Giúp tránh bị lặp lại ở các bẫy cục bộ dễ đoán.

#### 4. [Cục bộ] Luyện kim mô phỏng (Simulated Annealing)
- **Cấu trúc dữ liệu chính:** Biến `current`, nhiệt độ `temperature` ($T_0=10.0, T_{min}=0.01, \alpha=0.95$), và `rng`.
- **Cách sinh neighbor / expand:** Chọn ngẫu nhiên 1 láng giềng bất kỳ. Tính $\Delta E = h_{neighbor} - h_{current}$.
  - Nếu $\Delta E < 0$ (tốt hơn): Chấp nhận ngay.
  - Nếu $\Delta E \ge 0$ (tệ hơn): Chấp nhận với xác suất $P = e^{-\Delta E / T}$. Sau mỗi bước, giảm nhiệt độ $T = \alpha \times T$.
- **Điều kiện dừng:** Chạm đích, hoặc nhiệt độ giảm dưới $T_{min}$.
- **Điểm khác biệt:** Nhờ biến nhiệt độ $T$, giai đoạn đầu sẵn sàng chấp nhận các bước đi "tệ hơn" để nhảy vọt khỏi đỉnh đồi cục bộ. Khi $T$ giảm dần, thuật toán ổn định và hội tụ giống leo đồi.

#### 5. [Cục bộ] Tìm kiếm chùm cục bộ (Local Beam Search)
- **Cấu trúc dữ liệu chính:** Danh sách `beam` chứa $k=3$ nút tốt nhất.
- **Cách sinh neighbor / expand:** Ở mỗi vòng, sinh láng giềng của **tất cả** $k$ nút trong chùm. Lọc bỏ các trạng thái trùng lặp (`seen_states`). Gộp toàn bộ láng giềng lại và chọn ra đúng $k$ nút có $h(n)$ nhỏ nhất để đi tiếp.
- **Điều kiện dừng:** Bất kỳ nút nào trong chùm chạm đích, hoặc không còn láng giềng mới.
- **Điểm khác biệt:** Khác với việc chạy $k$ luồng leo đồi độc lập, Beam Search chia sẻ thông tin giữa các luồng: nếu một luồng tìm thấy vùng không gian tiềm năng, các láng giềng của nó có thể chiếm trọn toàn bộ danh sách `beam` của vòng tiếp theo.

#### 6. [Cục bộ] Leo đồi khởi động lại ngẫu nhiên (Random Restart Hill Climbing)
- **Cấu trúc dữ liệu chính:** Vòng lặp ngoài quản lý số lần restart (`max_restart = 12`). Vòng trong chạy Leo đồi dốc nhất (`max_steps_per_restart = 70`).
- **Cách sinh neighbor / expand:** Chạy leo đồi dốc nhất. Khi bị kẹt ở cực đại cục bộ mà chưa tới đích, hệ thống tạo một trạng thái bắt đầu hoàn toàn mới bằng `random_solvable_state` và tái khởi động leo đồi.
- **Điều kiện dừng:** Chạm đích ở một lần restart bất kỳ hoặc hết mốc 12 lần restart.
- **Điểm khác biệt:** Dùng chiến lược "làm lại từ đầu" từ nhiều tọa độ ngẫu nhiên khác nhau để giải quyết triệt để nhược điểm kẹt cục bộ của Hill Climbing.

---

### NHÓM 4: COMPLEX ENVIRONMENTS (MÔI TRƯỜNG PHỨC TẠP)

```mermaid
graph TD
    CMP[Complex Search] --> AO[AND-OR: Kế hoạch dự phòng]
    CMP --> NO[Không quan sát: Tìm kiếm trên Belief State]
    CMP --> PO[Quan sát 1 phần: Lọc Belief theo cảm biến]
    CMP --> ON[Online LRTA*: Vừa đi vừa học Heuristic]
```

#### 1. [Môi trường phức tạp] Tìm kiếm AND-OR (Môi trường bất định)
- **Cấu trúc dữ liệu chính:** Đệ quy hàm `or_search(state, path_set, depth)` kết hợp bảng `solution` lưu trữ chính sách.
- **Cách sinh neighbor / expand:** Môi trường mang tính bất định: hành động của tác tử có thể trượt sang hướng vuông góc (định đi Up nhưng trượt sang Left).
  - **Nút OR (Tác tử chọn):** Tác tử đưa ra quyết định hành động trong `MOVES`.
  - **Nút AND (Môi trường phản hồi):** Thuật toán phải duyệt qua toàn bộ các kết quả khả dĩ `nondeterministic_results(state, action)`.
- **Điều kiện dừng:** Chạm đích tại nhánh đệ quy, phát hiện chu trình (`state in path_set`), hoặc đạt mốc giới hạn độ sâu `ANDOR_MAX_DEPTH` (20).
- **Điểm khác biệt:** Đầu ra không phải là một chuỗi hành động đơn lẻ, mà là một **kế hoạch dự phòng (contingency plan / policy)**: hướng dẫn chi tiết tác tử cần làm gì ứng với mọi tình huống trượt trượt có thể xảy ra.

#### 2. [Môi trường phức tạp] Tìm kiếm không quan sát (Sensorless / Conformant)
- **Cấu trúc dữ liệu chính:** Hàng đợi FIFO `deque` chứa các **Belief State** (biểu diễn bằng `frozenset` của các tuple 3x3). Tập `explored_beliefs`.
- **Cách sinh neighbor / expand:** Tác tử không có cảm biến. Khi thực thi một `action`, thuật toán áp dụng hành động đó lên **tất cả** các trạng thái trong tập belief hiện tại (`belief_apply_action`). Các kết quả thu được gộp chung thành một tập belief mới.
- **Điều kiện dừng:** **Toàn bộ** các trạng thái trong tập belief hiện tại đều là đích (`belief_is_goal`).
- **Điểm khác biệt:** Chuyển dịch bài toán từ không gian trạng thái đơn sang không gian tập hợp trạng thái ($2^S$). Tác tử dùng các hành động có tính hội tụ cao để gom dần các thế cờ khả dĩ về đích mà không cần nhìn.

#### 3. [Môi trường phức tạp] Tìm kiếm quan sát một phần (Partial Observation)
- **Cấu trúc dữ liệu chính:** Hàng đợi FIFO `deque` chứa Belief State. Hàm cảm biến `observe_adjacent_tiles`.
- **Cách sinh neighbor / expand:** Tác tử trang bị cảm biến nhận diện được các ô kề sát ô trống `0`. Quá trình mở rộng gồm 2 giai đoạn:
  1. **Hành động (Action):** Dịch chuyển tập belief hiện tại.
  2. **Quan sát & Bộ lọc (Percept & Filter):** Các trạng thái con sinh ra được phân nhóm dựa trên kết quả cảm biến `observe_adjacent_tiles`. Để mô phỏng nhánh tiêu biểu, thuật toán giữ lại nhóm trạng thái lớn nhất.
- **Điều kiện dừng:** Toàn bộ trạng thái trong tập belief hiện tại thuộc tập đích.
- **Điểm khác biệt:** Dùng cảm biến để lập tức loại bỏ (tỉa) các trạng thái không khớp với quan sát thực tế, giúp tập belief thu nhỏ cực nhanh so với Sensorless.

#### 4. [Môi trường phức tạp] Tìm kiếm trực tuyến (Online Search - LRTA*)
- **Cấu trúc dữ liệu chính:** Bảng băm `H` lưu trữ ước lượng heuristic học được (Learned Heuristic) cho từng trạng thái.
- **Cách sinh neighbor / expand:** Tác tử thực sự đứng tại `current_state` trong môi trường thực tế.
  - Đánh giá $f(next) = 1 + H.get(next, h(next))$ cho 4 ô láng giềng.
  - Chọn di chuyển sang ô có $f$ nhỏ nhất.
  - Cập nhật lại giá trị H của ô vừa rời đi: $H[current] = \max(h(current), \min f)$.
- **Điều kiện dừng:** Trạng thái hiện tại thuộc tập đích hoặc rơi vào bế tắc.
- **Điểm khác biệt:** Hoạt động theo cơ chế đan xen trực tiếp giữa tính toán và thực thi hành động thực tế. Tác tử vừa đi vừa "học" để lấp đầy các bẫy cục bộ bằng chi phí thực tế.

---

### NHÓM 5: CSP SEARCH (TÌM KIẾM THỎA MÃN RÀNG BUỘC)
Trong AI Search Lab, bài toán 8-puzzle được mô hình hóa dưới dạng CSP: Tìm một chuỗi gán `CSP_K = 15` hành động liên tiếp sao cho không hành động nào triệt tiêu hành động ngay trước nó (ví dụ: đi Up rồi lập tức đi Down) và kết quả cuối cùng chạm đích.

```mermaid
graph TD
    CSP[CSP Search] --> BT[Quay lui: đệ quy gán biến]
    CSP --> FC[Kiểm tra phía trước: Look-ahead tỉa nhánh]
    CSP --> MC[Min-Conflicts: Tối ưu cục bộ sửa lỗi]
    CSP --> AC3[AC-3 / MAC: Duy trì nhất quán cung]
```

#### 1. [CSP] Quay lui (Backtracking)
- **Cấu trúc dữ liệu chính:** Đệ quy DFS `backtrack(assignment, current_state)`.
- **Cách sinh neighbor / expand:** Lần lượt gán hành động tiếp theo từ miền `["Up", "Down", "Left", "Right"]`.
- **Kiểm tra ràng buộc:** Kiểm tra `action != get_opposite_action(last_action)`. Nếu hành động vi phạm biên (`move_state == None`), lập tức quay lui (backtrack).
- **Điều kiện dừng:** Trạng thái thuộc tập đích hoặc chuỗi gán đạt mốc `CSP_K`.
- **Điểm khác biệt:** Kiểm tra ràng buộc thô sau mỗi lần gán, quay lui khi bế tắc.

#### 2. [CSP] Kiểm tra phía trước (Forward Checking - FC)
- **Cấu trúc dữ liệu chính:** Đệ quy DFS `backtrack_fc`.
- **Cách sinh neighbor / expand:** Tương tự Quay lui nhưng tích hợp cơ chế **nhìn trước (look-ahead)** thông qua Heuristic.
- **Kiểm tra ràng buộc:** Tính $h(current\_state)$ và số bước còn lại $rem = CSP\_K - len(assignment)$. Nếu $h > rem$, tức là dù đi hoàn hảo cũng không thể tới đích trong số bước còn lại $\rightarrow$ Lập tức Cắt tỉa (PRUNE) nhánh này.
- **Điều kiện dừng:** Trạng thái thuộc tập đích.
- **Điểm khác biệt:** Nhận diện sớm các nhánh vô nghiệm nhờ đánh giá ràng buộc tương lai, tiết kiệm chi phí duyệt khổng lồ so với Backtracking thuần.

#### 3. [CSP] Tối thiểu mâu thuẫn (Min-Conflicts)
- **Cấu trúc dữ liệu chính:** Vòng lặp tối ưu cục bộ trên toàn bộ chuỗi gán `assignment` ($K=15$). Hàm `evaluate(assign)` tính điểm mâu thuẫn.
- **Cách sinh neighbor / expand:** Khởi tạo ngẫu nhiên chuỗi 15 hành động hợp lệ. Ở mỗi vòng lặp, chọn ngẫu nhiên 1 vị trí `idx_to_change` trong chuỗi và thử nghiệm thay thế bằng 4 hành động `Up, Down, Left, Right`.
- **Đánh giá mâu thuẫn:** `conflicts = (số bước vi phạm * 10) + h(final_state)`. Chọn hành động mang lại số `conflicts` nhỏ nhất.
- **Điều kiện dừng:** `conflicts == 0` và `final_state` thuộc tập đích, hoặc hết số vòng lặp `CSP_MAX_EXPAND`.
- **Điểm khác biệt:** Tiếp cận theo hướng sửa chữa mâu thuẫn (Repair-based), rất phù hợp cho các bài toán ràng buộc quy mô lớn.

#### 4. [CSP] MAC (Maintaining Arc Consistency / AC-3)
- **Cấu trúc dữ liệu chính:** Đệ quy DFS kết hợp cấu trúc dữ liệu bảng `domains` (miền giá trị của 15 biến hành động).
- **Cách sinh neighbor / expand:** Tại bước `idx`, duyệt các hành động trong `domains[idx]`.
- **Duy trì nhất quán cung (MAC):** Ngay khi gán `action` tại `idx`, hệ thống thực hiện tỉa miền giá trị của biến tiếp theo `next_domains[idx+1]`: loại bỏ hành động đối lập `opposite`. Nếu miền giá trị của biến tiếp theo bị rỗng (`len == 0`), quay lui ngay lập tức.
- **Điều kiện dừng:** Trạng thái thuộc tập đích.
- **Điểm khác biệt:** Lan truyền ràng buộc trực tiếp vào miền giá trị của các biến liền kề (Arc Consistency) trước khi bước vào đệ quy, đảm bảo tính nhất quán tối đa.

---

### NHÓM 6: ADVERSARIAL SEARCH (TÌM KIẾM ĐỐI KHÁNG)
Mô hình hóa bài toán dưới dạng trò chơi luân phiên giữa Tác tử `MAX` (muốn tiến gần đích, tối đa hóa tiện ích $\text{Utility} = -h(state)$) và Đối thủ `MIN` (muốn kéo xa đích, tối thiểu hóa tiện ích).

```mermaid
graph TD
    ADV[Adversarial Search] --> MM[Minimax: Duyệt cây trò chơi d=2]
    ADV --> AB[Alpha-Beta: Cắt tỉa Alpha-Beta d=4]
    ADV --> EX[Expectimax: Môi trường ngẫu nhiên d=2]
```

#### 1. [Đối kháng] Minimax
- **Cấu trúc dữ liệu chính:** Vòng lặp trò chơi `game_turns = 15`. Cây trò chơi đệ quy `minimax(state, depth, is_max)`.
- **Cách sinh neighbor / expand:** 
  - Lượt MAX: Lựa chọn hành động mang lại giá trị `max_eval` lớn nhất từ các nút con.
  - Lượt MIN: Lựa chọn hành động mang lại giá trị `min_eval` nhỏ nhất từ các nút con.
  - Chiều sâu tìm kiếm bị giới hạn ở `max_depth = 2`.
- **Điều kiện dừng:** Chạm đích, hết 15 lượt, hoặc bế tắc.
- **Điểm khác biệt:** Duyệt cạn toàn bộ cây trò chơi tới độ sâu giới hạn. Đưa ra quyết định chính xác tuyệt đối theo giả định đối thủ chơi hoàn hảo, nhưng tốn chi phí $O(b^m)$.

#### 2. [Đối kháng] Cắt tỉa Alpha-Beta (Alpha-Beta Pruning)
- **Cấu trúc dữ liệu chính:** Tương tự Minimax nhưng bổ sung hai tham số `alpha` (giá trị tốt nhất của MAX) và `beta` (giá trị tốt nhất của MIN) trong hàm đệ quy.
- **Cách sinh neighbor / expand:**
  - Lượt MAX: Cập nhật `alpha = max(alpha, ev)`. Nếu `beta <= alpha`, dừng duyệt các con còn lại (Beta cutoff).
  - Lượt MIN: Cập nhật `beta = min(beta, ev)`. Nếu `beta <= alpha`, dừng duyệt các con còn lại (Alpha cutoff).
- **Điều kiện dừng:** Chạm đích, hết 15 lượt, hoặc bế tắc.
- **Điểm khác biệt:** Cắt tỉa các nhánh không thể làm thay đổi quyết định của nút gốc. Giúp tăng gấp đôi độ sâu tìm kiếm trong cùng khoảng thời gian (`max_depth = 4`), mang lại nước đi thông minh hơn đáng kể.

#### 3. [Đối kháng] Expectimax
- **Cấu trúc dữ liệu chính:** Vòng lặp trò chơi luân phiên giữa `MAX` (Tác tử) và `CHANCE` (Môi trường ngẫu nhiên). Đệ quy `expectimax`.
- **Cách sinh neighbor / expand:**
  - Lượt MAX: Chọn hành động tối đa hóa giá trị kỳ vọng (Expected Utility).
  - Lượt CHANCE (Nút cơ hội): Thay vì chọn giá trị nhỏ nhất như MIN, thuật toán tính **trung bình cộng (average)** tiện ích của tất cả các hành động hợp lệ, mô phỏng môi trường chọn ngẫu nhiên với phân phối đều.
- **Điều kiện dừng:** Chạm đích, hết 15 lượt, hoặc bế tắc.
- **Điểm khác biệt:** Phù hợp với thực tế khi đối thủ hoặc môi trường không hành động thù địch tối ưu (như MIN) mà mang tính ngẫu nhiên (súc sắc, trượt lề).

---

## 3. CHẾ ĐỘ ĐA GOAL (MULTIPLE GOALS)

Hệ thống AI Search Lab cho phép người dùng cấu hình nhiều trạng thái đích cùng lúc (ví dụ: `123/804/765` và `123/456/780`). Dưới đây là chiến lược xử lý cốt lõi:

```mermaid
graph LR
    ST[Trạng thái hiện tại] -->|Manhattan = 4| GA[Goal A]
    ST -->|Manhattan = 2| GB[Goal B]
    GB -->|Được chọn làm h| HN[h n = 2]
```

### Cách chọn goal để tính h(n)
- Trong hàm `common.heuristic(state, goals)`, heuristic của một trạng thái `state` được định nghĩa là giá trị khoảng cách Manhattan **nhỏ nhất** tới bất kỳ `goal` nào trong tập `goals`:
  $$h(n) = \min_{g \in goals} \text{Manhattan}(n, g)$$
- Hàm `common.nearest_goal(state, goals)` sẽ trả về chính xác mục tiêu `goal` nào mang lại giá trị Manhattan tối thiểu đó để hiển thị trên giao diện (mục Đích gần nhất).

### Chiến lược xử lý khi có nhiều goal state
1. **Tập hợp hóa đích (Goal Set Checking):** Toàn bộ các mốc đích được gom vào cấu trúc `goal_set = set(goals)`. Điều kiện dừng `is_goal` của các thuật toán chuyển từ phép so sánh đơn `state == goal` sang phép kiểm tra thuộc tập hợp `state in goal_set` (với tốc độ truy xuất $O(1)$).
2. **Heuristic thích ứng động (Dynamic Goal Switching):** Khi tác tử di chuyển trong không হ্রাস space, mục tiêu "gần nhất" có thể thay đổi linh hoạt. Giai đoạn đầu tác tử có thể hướng về `Goal A`, nhưng nếu gặp vật cản hoặc rẽ nhánh khiến khoảng cách tới `Goal B` trở nên ngắn hơn, $h(n)$ sẽ tự động chuyển sang ước lượng theo `Goal B`.
3. **Tương thích Belief State:** Trong các thuật toán phức tạp (Sensorless / Partial Obs), hàm `belief_is_goal` đảm bảo **tất cả** các trạng thái khả dĩ trong tập belief hiện tại đều phải nằm trong `goal_set` (không nhất thiết phải cùng một goal, miễn là mỗi trạng thái đều chạm một mốc đích nào đó trong tập).
