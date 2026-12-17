// 05_lab/string_demo.cpp —— std::string 实测
// 编译: g++ -std=c++17 -Wall -Wextra -O0 string_demo.cpp -o string_demo
#include <charconv>
#include <cstdio>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>

int main() {
    std::puts("=== 1. 基本操作：长度 / 拼接 / 查找 ===");
    std::string topic = "/scan";
    std::cout << "  topic = " << topic << ", size = " << topic.size() << "\n";
    topic += "_raw";
    std::cout << "  topic += \"_raw\" -> " << topic << "\n";
    std::cout << "  find(\"scan\") = " << topic.find("scan") << "\n";
    std::cout << "  npos = " << std::string::npos << "\n";
    std::cout << "  找不到 \"lidar\" 的结果 == npos ? "
              << (topic.find("lidar") == std::string::npos) << "\n";

    std::puts("\n=== 2. substr 截取与越界异常 ===");
    std::string frame = "base_link";
    std::cout << "  substr(0,4) = " << frame.substr(0, 4) << "\n";
    try {
        std::cout << frame.substr(99) << "\n";
    } catch (const std::exception& e) {
        std::cout << "  substr(99) 抛异常: " << e.what() << "\n";
    }

    std::puts("\n=== 3. 字符串 <-> 数值 ===");
    std::string s = "0.001";
    double step = std::stod(s);
    int n = std::stoi("360");
    std::cout << "  stod(\"0.001\") = " << step << ", stoi(\"360\") = " << n << "\n";
    std::cout << "  to_string(step) = " << std::to_string(step) << "\n";
    // C++17 from_chars：不抛异常，返回错误码
    float fv = 0.f;
    const char* buf = "1.5e-3";
    auto res = std::from_chars(buf, buf + 6, fv);
    std::cout << "  from_chars(\"1.5e-3\") = " << fv
              << ", 错误码 = " << static_cast<int>(res.ec) << "\n";
    try {
        std::stod("not-a-number");
    } catch (const std::exception& e) {
        std::cout << "  stod(\"not-a-number\") 抛异常: " << e.what() << "\n";
    }

    std::puts("\n=== 4. c_str() / string_view 都是临时视图 ===");
    {
        const char* p;
        {
            std::string t = "/odom";
            p = t.c_str();
        }  // t 在此析构，p 变成悬垂指针
        std::cout << "  离开作用域后读 p: [" << p << "]  // 悬垂，读到的是残留内容\n";
    }
    {
        std::string_view sv = std::string("/scan_raw");  // 临时串立刻析构
        std::cout << "  string_view size = " << sv.size()
                  << ", 读内容: [" << sv << "]  // 临时串已销毁，属于悬垂\n";
    }

    std::puts("\n=== 5. 比较：compare 三态 ===");
    std::string a = "base_link", b = "odom";
    std::cout << "  compare(\"odom\") = " << a.compare(b) << "  // <0 小于, 0 相等, >0 大于\n";
    std::cout << "  字符串拼接: \"" << a + "/" + b << "\"\n";
    return 0;
}
