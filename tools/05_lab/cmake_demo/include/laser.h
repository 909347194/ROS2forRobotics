// laser.h —— 只放声明，不放实现
#pragma once

struct LaserPoint {
    float angle;
    float range;
};

// 返回最近障碍物的距离；n 是点数；points 不能为 nullptr
float nearest(const LaserPoint* points, int n);
