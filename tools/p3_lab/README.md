# P3 · 栅格 A* 寻路工具（16 页）

读完 C13（树、哈希与图）之后的第三个项目：**20×20 栅格地图上跑 A*，把「搜过哪里」打成 ASCII 看**。

| 文件 | 作用 |
|---|---|
| `maps/room20.txt` | 20×20 地图：外框墙 + 竖墙(x=10, y=1..11) + 横墙(y=12, x=12..18) + 两块箱子 + 斜挡板，起点 (1,1)、终点 (18,18) |
| `include/grid.hpp` `src/grid.cpp` | `Grid`：解析文本地图、越界判定、起点/终点 |
| `include/ring_buffer.hpp` | `RingBuffer<T,N>`：固定容量环形缓冲（最近 24 个扩展节点） |
| `include/astar.hpp` `src/astar.cpp` | A*：`priority_queue`（小顶堆仿函数）+ `unordered_map` 存 g + 8 邻域/4 邻域 + octile/曼哈顿 |
| `src/main.cpp` | 命令行：对比表 + ASCII 搜索快照 + 路径坐标 |
| `CMakeLists.txt` | `grid_core` 静态库 + `astar` 可执行文件（拆库） |

## 怎么跑

```bash
cd tools/p3_lab
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4
./build/astar maps/room20.txt --every 40     # 八邻域，每 40 次扩展拍一张
./build/astar maps/room20.txt --four         # 四邻域对比
./build/astar maps/room20.txt --path         # 打印路径坐标
```

## 实测输出（本机 g++ 13.3 · -O2）

```
邻域   路径长 步数 扩展节点   入队 旧条目 峰值open
八邻域     26.38     22        82      164       10        75
四邻域     34.00     35       109      163        0        55

结论: 八邻域走了 26.4 步，扩展了 82 个节点（全图 400 格，占 20%）
```

快照图例：`#` 墙 · `.` 空地 · `o` 开放集（frontier）· `x` 已扩展 · `*` 最近 24 个 · `S`/`G` 起终点。
完整输出见 `out/OBSERVED.txt`。

## 三个容易被忽略的点

1. **优先队列是大顶堆**：`std::priority_queue` 默认取最大，要小顶堆必须给仿函数 `GreaterF`。
2. **重复入队要跳过**：同一个格子可能以更差的 g 先入队，出队时用 `closed` 数组判一次。
   本图八邻域 164 次入队、10 条旧条目被这一句挡掉（四邻域是 0 条）——
   这就是「旧条目」那一列在看的数。
3. **斜着走不许切墙角**：对角移动前要检查两个正交邻格都通，否则路径会从墙缝里穿过去。
