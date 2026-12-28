// 05_lab/laser_demo.cpp —— 机器人场景：一帧 360 点激光存进 vector 并统计
// 编译: g++ -std=c++17 -Wall -Wextra -O2 laser_demo.cpp -o laser_demo
// 说明：本机没有激光传感器，这里用确定公式合成一帧，演示 vector 的用法与统计口径。
#include <cmath>
#include <cstdio>
#include <vector>

struct LaserPoint {
    float angle;
    float range;
};

int main() {
    constexpr int N = 360;
    std::vector<LaserPoint> scan;
    scan.reserve(N);  // 已知 360 点：先留够位置，避免反复扩容搬家

    for (int i = 0; i < N; ++i) {
        float angle = static_cast<float>(i) * 2.0f * 3.14159265f / N;
        // 模拟走廊：正前方 0.8 m，两侧随角度拉远
        float range = 0.8f + 1.5f * std::fabs(std::sin(angle));
        scan.push_back({angle, range});
    }

    float nearest = scan[0].range;
    double sum = 0.0;
    for (const auto& p : scan) {  // 只读遍历：const 引用，不拷贝
        if (p.range < nearest) nearest = p.range;
        sum += p.range;
    }
    float nearest_angle = 0.f;
    for (const auto& p : scan) {
        if (p.range == nearest) {
            nearest_angle = p.angle * 180.0f / 3.14159265f;
            break;
        }
    }
    std::printf("点数=%d  size=%zu  capacity=%zu\n", N, scan.size(), scan.capacity());
    std::printf("最近障碍=%.3f m @ %.1f°\n", nearest, nearest_angle);
    std::printf("平均距离=%.3f m\n", sum / N);
    return 0;
}