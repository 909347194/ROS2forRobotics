// 验证 STL 行为：算法返回值陷阱 / binary_search vs lower_bound / 集合算法 / 内建函数对象
// 编译器：g++ 13.3 -std=c++17
#include <algorithm>
#include <functional>
#include <iostream>
#include <iterator>
#include <numeric>
#include <set>
#include <string>
#include <vector>

static void hdr(const char* s) { std::cout << "\n== " << s << " ==\n"; }

int main() {
  hdr("1) remove_if 不删元素，只把尾部挪上来");
  std::vector<int> v{1, 2, 3, 4, 5, 6};
  auto it = std::remove_if(v.begin(), v.end(), [](int x) { return x % 2 == 0; });
  std::cout << "  原 size = " << v.size() << "（没变）\n";
  std::cout << "  新 end 位置 = " << (it - v.begin()) << "\n";
  std::cout << "  剩余内容 = ";
  for (int x : v) std::cout << x << ' ';
  std::cout << "\n  -> 必须 erase(it, end) 才真删\n";

  hdr("2) binary_search 只答在不在，lower_bound 答在哪");
  std::vector<double> sorted{0.1, 0.5, 0.9, 1.5, 2.5};
  std::cout << "  sorted = 0.1 0.5 0.9 1.5 2.5\n";
  for (double t : {0.5, 1.0}) {
    bool in = std::binary_search(sorted.begin(), sorted.end(), t);
    auto lb = std::lower_bound(sorted.begin(), sorted.end(), t);
    std::cout << "  查 " << t << " : binary_search=" << (in ? "true" : "false")
              << "  lower_bound 位置=" << (lb - sorted.begin())
              << "  *it=" << *lb << "\n";
  }
  std::vector<double> unsorted{2.5, 0.1, 0.9, 0.5};
  std::cout << "  未排序数组 {2.5,0.1,0.9,0.5} 查 0.5: binary_search="
            << (std::binary_search(unsorted.begin(), unsorted.end(), 0.5) ? "true" : "false")
            << "  <- 前提是已排序，否则结果是未定义行为\n";

  hdr("3) adjacent_find：找相邻重复");
  std::vector<double> beam{0.81, 0.83, 0.85, 0.85, 0.86, 0.90};
  auto ad = std::adjacent_find(beam.begin(), beam.end());
  std::cout << "  重复值 = " << *ad << "，位置 = " << (ad - beam.begin()) << "\n";

  hdr("4) replace 返回 void，只原地改");
  std::vector<int> r{1, 0, 2, 0, 3};
  std::replace(r.begin(), r.end(), 0, -1);   // 返回 void，不能接
  std::cout << "  replace(0->-1) 后 size=" << r.size() << "  内容 = ";
  for (int x : r) std::cout << x << ' ';
  std::cout << "\n  <- 返回 void，删不掉长度；remove_if 才返回新 end\n";

  hdr("5) 集合算法三件套：两个已排序区间");
  std::vector<int> a{1, 3, 5, 7, 9};   // 传感器 A 覆盖
  std::vector<int> b{2, 3, 5, 8};      // 传感器 B 覆盖
  std::vector<int> inter, uni, diff;
  std::set_intersection(a.begin(), a.end(), b.begin(), b.end(),
                        std::back_inserter(inter));
  std::set_union(a.begin(), a.end(), b.begin(), b.end(), std::back_inserter(uni));
  std::set_difference(a.begin(), a.end(), b.begin(), b.end(),
                      std::back_inserter(diff));
  auto pr = [](const char* n, const std::vector<int>& v) {
    std::cout << "  " << n << " = {";
    for (size_t i = 0; i < v.size(); ++i) std::cout << (i ? ", " : "") << v[i];
    std::cout << "}\n";
  };
  pr("交集 set_intersection", inter);
  pr("并集 set_union", uni);
  pr("A-B set_difference", diff);

  hdr("6) 内建函数对象：读存量代码要认得");
  std::vector<int> x{3, 1, 4, 1, 5};
  std::sort(x.begin(), x.end(), std::greater<int>());
  std::cout << "  greater<int>() 降序 = ";
  for (int v : x) std::cout << v << ' ';
  std::cout << "\n";
  std::vector<int> p{1, 2, 3}, q{10, 20, 30};
  std::transform(p.begin(), p.end(), q.begin(), q.begin(), std::plus<int>());
  std::cout << "  plus<int>()    p+q = ";
  for (int v : q) std::cout << v << ' ';
  std::cout << "\n";
  std::cout << "  negate<int>()(5) = " << std::negate<int>()(5) << "\n";
  auto is_pos = [](int v) { return v > 0; };
  auto is_nonpos = std::not_fn(is_pos);   // C++17 起 not1 已弃用
  std::cout << "  not_fn(is_positive)(-5) = " << std::boolalpha << is_nonpos(-5)
            << "  (负数不是正的 -> 取反为 true)\n";

  hdr("7) equal_range：一次拿到上下界");
  std::vector<int> e{1, 2, 2, 2, 3, 5};
  auto rg = std::equal_range(e.begin(), e.end(), 2);
  std::cout << "  2 的区间 = [" << (rg.first - e.begin()) << ", "
            << (rg.second - e.begin()) << ")\n";
  return 0;
}
