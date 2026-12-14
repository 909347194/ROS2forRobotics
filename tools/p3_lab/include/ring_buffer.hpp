// P3 的环形缓冲：固定容量，满了就挤掉最老的 —— 不分配、不拷贝
//
// A* 里用它当「飞行记录仪」：只留最近 N 个扩展过的节点，用来在打印的搜索过程里
// 标出「刚刚扫过哪里」。容量固定，跑一万次扩展也不会多要一字节内存。
#pragma once

#include <cstddef>
#include <vector>

namespace gridlab {

template <class T, std::size_t N>
class RingBuffer {
 public:
  void push(const T& v) {
    if (buf_.size() < N) {
      buf_.push_back(v);
    } else {
      buf_[head_] = v;
      head_ = (head_ + 1) % N;
    }
    ++count_;
  }

  std::size_t size() const { return buf_.size(); }
  bool empty() const { return buf_.empty(); }
  std::size_t total() const { return count_; }   // 一共推进来过多少个

  // 按「从旧到新」的顺序取第 i 个
  const T& operator[](std::size_t i) const {
    if (buf_.size() < N) return buf_[i];
    return buf_[(head_ + i) % N];
  }

 private:
  std::vector<T> buf_;
  std::size_t head_ = 0;
  std::size_t count_ = 0;
};

}  // namespace gridlab
