// 验证 string 接口的边界行为
#include <iostream>
#include <string>
#include <string_view>
static void hdr(const char* s){ std::cout<<"\n== "<<s<<" ==\n"; }
int main(){
  hdr("1) find / npos：没找到返回 npos，不是 -1");
  std::string topic = "/scan";
  std::cout << "  find(\"scan\")      = " << topic.find("scan") << "\n";
  std::cout << "  find(\"lidar\")     = " << topic.find("lidar") << "  (== string::npos)\n";
  std::cout << "  npos 的真实值      = " << std::string::npos << " (无符号，等于最大)\n";
  if (topic.find("lidar") == std::string::npos) std::cout << "  判定要跟 npos 比，不能跟 -1 比\n";
  if (topic.find("lidar") != std::string::npos) { } else { std::cout << "  != npos 分支：找不到\n"; }

  hdr("2) substr：越界抛异常，不静默截断");
  std::string s = "/scan_front";
  std::cout << "  substr(1, 4)  = " << s.substr(1, 4) << "\n";
  try {
    std::cout << "  substr(99)    = " << s.substr(99) << "\n";
  } catch (const std::out_of_range& e) {
    std::cout << "  substr(99)    抛异常: " << e.what() << "\n";
  }
  std::cout << "  at(99) 同样抛 std::out_of_range\n";

  hdr("3) compare 返回三态，不是 bool");
  std::string a = "base_link", b = "odom";
  int c1 = a.compare(b);
  std::cout << "  \"base_link\".compare(\"odom\") = " << c1 << " (>0 表示 a 大)\n";
  std::cout << "  \"odom\".compare(\"base_link\") = " << b.compare(a) << " (<0)\n";
  std::cout << "  相等时 = 0\n";

  hdr("4) erase / replace：都是原地改，返回新 end");
  std::string t = "front_left";
  t.erase(5);
  std::cout << "  erase(5) 后 = " << t << "\n";
  std::string u = "a_b_c";
  u.replace(2, 1, "-");
  std::cout << "  replace 后  = " << u << "\n";

  hdr("5) c_str 与 string_view 的边界");
  const char* raw = s.c_str();
  std::cout << "  c_str() 返回 const char*，指向内部缓冲，raw[0]=" << raw[0] << "\n";
  std::string_view sv(s);
  std::cout << "  string_view 不拥有内存，长度=" << sv.size()
            << "，切片 substr(1,4)=" << sv.substr(1, 4) << "\n";
  std::cout << "  临时 string 的 view 会悬垂：\n";
  std::string_view bad;
  { std::string tmp = "temporary"; bad = std::string_view(tmp); }
  std::cout << "  tmp 已析构，bad.size() 仍是 " << bad.size() << "（但指向已释放内存）\n";

  hdr("6) += 与 + 的代价");
  std::string acc; acc.reserve(64);
  std::cout << "  reserve 后 += 不反复扩容\n";
  return 0;
}
