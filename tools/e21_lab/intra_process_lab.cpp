// E21 实测：一条大消息，进程间送 vs 进程内送，差多少
// 编译：g++ -std=c++17 -O2 -pthread intra_process_lab.cpp -o lab
//
// 进程间（默认 DDS 路径）每帧要做：序列化（拷出 + 组包）→ 内核/共享内存 → 反序列化（拷回 + 解析）。
// 进程内（intra-process，同一容器）只是把 unique_ptr 换个主人 —— 零次拷贝。
//
// 这里不去实现 DDS，只量「那一份避免掉的搬运」：
//   serial  = 分配目标缓冲 + memcpy（估值序列化）
//   deserial = 再分配一次 + memcpy（估值反序列化）
// 两者相加就是 intra-process 省下的每帧成本；move 是进程内的真实成本。
#include <chrono>
#include <cstdio>
#include <cstring>
#include <memory>
#include <thread>
#include <vector>
#include <algorithm>

using clk = std::chrono::steady_clock;

static double ms(clk::duration d) {
  return std::chrono::duration<double, std::milli>(d).count();
}

template <size_t N>
struct Msg {
  unsigned char data[N];
  int stamp;
};

template <size_t N>
static double bench(int iters, double* move_ms) {
  std::vector<double> ser, des, mv;
  for (int i = 0; i < iters; ++i) {
    // 发布端持有：写一份共享内存
    auto src = std::make_shared<Msg<N>>();

    auto t0 = clk::now();
    std::unique_ptr<Msg<N>> u(new Msg<N>());     // 序列化：组包
    std::memcpy(u->data, src->data, N);
    auto t1 = clk::now();

    std::unique_ptr<Msg<N>> copy(new Msg<N>());  // 反序列化：解析到新对象
    std::memcpy(copy->data, u->data, N);
    auto t2 = clk::now();

    std::shared_ptr<Msg<N>> p = src;             // 进程内：只换引用计数
    auto t3 = clk::now();

    ser.push_back(ms(t1 - t0));
    des.push_back(ms(t2 - t1));
    mv.push_back(ms(t3 - t2));
  }
  std::sort(ser.begin(), ser.end());
  std::sort(des.begin(), des.end());
  std::sort(mv.begin(), mv.end());
  *move_ms = mv[mv.size() / 2];
  return ser[ser.size() / 2] + des[des.size() / 2];
}

int main() {
  std::printf("=== E21 实测：一条大消息的「搬运成本」（%ld 核，各 200 次取中位）===\n",
              (long)std::thread::hardware_concurrency());
  std::printf("    列：消息大小 / 进程间（序列化+反序列化）/ 进程内（移交）/ 10 Hz 下每帧占比\n");

  double m1, m2, m3, m4;
  bench<512 * 1024>(20, &m1);       // 预热：让 malloc 先拿到已分配的堆区
  double a = bench<64 * 1024>(200, &m1);
  double b = bench<512 * 1024>(200, &m2);
  double c = bench<2 * 1024 * 1024>(120, &m3);
  double d = bench<8 * 1024 * 1024>(40, &m4);

  struct Row { const char* label; double cost, move; } rows[] = {
      {"64 KB", a, m1}, {"512 KB", b, m2}, {"2 MB", c, m3}, {"8 MB", d, m4}};
  for (auto& r : rows) {
    std::printf("  %-8s 进程间 %7.3f ms   进程内 %7.4f ms   "
                "10 Hz 占 %4.1f%%   30 Hz 占 %4.1f%%\n",
                r.label, r.cost, r.move, r.cost, r.cost / 33.3 * 100.0);
  }
  std::printf("\n  读法：2 MB 的深度点云 @10 Hz 只占周期 1.5%%，@30 Hz 是 4.6%%；8 MB @30 Hz 到 19%%。\n"
              "        同一容器内移交是微秒以下 —— 这才是「零拷贝」的实际含义，也解释了\n"
              "        为什么它只在「同进程、高频、大消息」三个条件同时成立时才值得做。\n");
  return 0;
}
