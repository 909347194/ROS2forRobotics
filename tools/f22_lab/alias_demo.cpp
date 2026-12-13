// 演示：三种「别名」写法在 Eigen 3.4 默认配置下的真实后果
// 编译：g++ -std=c++17 -O2 -I /tmp/eigen34 alias_demo.cpp -o demo
// 用法：./demo 1 | 2 | 3
#include <Eigen/Dense>
#include <cstdio>
#include <cstdlib>
using namespace Eigen;
int main(int argc, char** argv) {
    int mode = argc > 1 ? std::atoi(argv[1]) : 1;
    Matrix3d m; m << 1, 2, 3, 4, 5, 6, 7, 8, 9;
    if (mode == 1) {                 // 转置自身
        std::printf("case 1: m = m.transpose()\n");
        m = m.transpose();
        std::printf("result diag: %.1f %.1f %.1f\n", m(0,0), m(1,1), m(2,2));
    } else if (mode == 2) {          // 自乘
        std::printf("case 2: A = A * A\n");
        m = m * m;
        std::printf("result (0,0): %.1f\n", m(0,0));
    } else {                         // 块重叠
        std::printf("case 3: topRows(2) = bottomRows(2)\n");
        MatrixXd b(4, 3); b.setRandom();
        b.topRows(2) = b.bottomRows(2);
        std::printf("result (0,0): %.4f\n", b(0,0));
    }
    return 0;
}
