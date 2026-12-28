// laser.cpp —— 实现部分
#include "laser.h"

float nearest(const LaserPoint* points, int n) {
    float min = points[0].range;
    for (int i = 1; i < n; ++i) {
        if (points[i].range < min) min = points[i].range;
    }
    return min;
}
