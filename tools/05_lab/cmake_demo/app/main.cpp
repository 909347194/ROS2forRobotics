// main.cpp —— 只负责组装与调用
#include <iostream>
#include "laser.h"

int main() {
    LaserPoint pts[] = {
        {0.0f, 1.0f}, {1.0f, 0.5f}, {2.0f, 2.0f},
    };
    std::cout << "nearest = " << nearest(pts, 3) << "\n";
    return 0;
}
