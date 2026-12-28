// 05_lab/string_demo.cpp —— std::string 基本操作、数值互转与视图边界实测
// 编译: g++ -std=c++17 -Wall -Wextra -O0 string_demo.cpp -o string_demo
#include <charconv>
#include <cstdio>
#include <exception>
#include <string>
#include <string_view>

int main() {
    std::puts("=== 1. 创建 / 拼接 / 查找 ===");
    std::string topic = "/scan";
    std::printf("  topic=\"%s\"  size=%zu\n", topic.c_str(), topic.size());
    topic += "_raw";  // 原地追加
    std::printf("  += \"_raw\" -> \"%s\"  size=%zu\n", topic.c_str(), topic.size());
    std::printf("  find(\"scan\") = %zu\n", topic.find("scan"));
    std::printf("  find(\"lidar\") == npos ? %d\n",
                topic.find("lidar") == std::string::npos);
    std::printf("  npos = %zu\n", std::string::npos);

    std::puts("\n=== 2. substr 截取与越界 ===");
    std::string frame = "base_link";
    std::printf("  \"%s\".substr(0, 4) = \"%s\"\n",
                frame.c_str(), frame.substr(0, 4).c_str());
    try {
        frame.substr(99);
    } catch (const std::exception& e) {
        std::printf("  substr(99) 抛出: %s\n", e.what());
    }

    std::puts("\n=== 3. 字符串 <-> 数值 ===");
    double step = std::stod("0.001");
    int n = std::stoi("360");
    std::printf("  stod(\"0.001\")=%g  stoi(\"360\")=%d\n", step, n);
    std::printf("  to_string(0.001) = \"%s\"\n", std::to_string(step).c_str());
    float fv = 0.f;
    const char* buf = "1.5e-3";
    auto res = std::from_chars(buf, buf + 6, fv);
    std::printf("  from_chars(\"1.5e-3\")=%g  错误码=%d\n",
                fv, static_cast<int>(res.ec));
    try {
        std::stod("not-a-number");
    } catch (const std::exception& e) {
        std::printf("  stod(\"not-a-number\") 抛出: %s\n", e.what());
    }

    std::puts("\n=== 4. c_str() / string_view 只是视图 ===");
    {
        const char* p = nullptr;
        {
            std::string t = "/odom";
            p = t.c_str();
        }  // t 在此析构，p 变成悬垂指针
        std::printf("  作用域外读 p: [%s]  // 悬垂，读到残留（未定义行为）\n", p);
    }
    {
        std::string_view sv = std::string("/scan_raw");  // 临时串立刻销毁
        std::printf("  string_view size=%zu 读内容: [%.*s]  // 悬垂\n",
                    sv.size(), static_cast<int>(sv.size()), sv.data());
    }

    std::puts("\n=== 5. 比较 compare ===");
    std::string a = "base_link", b = "odom";
    std::printf("  \"base_link\".compare(\"odom\") = %d\n", a.compare(b));
    return 0;
}