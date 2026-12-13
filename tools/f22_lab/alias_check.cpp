// 复核：不写 .eval() 的自乘、块重叠，结果是否仍然正确
#include <Eigen/Dense>
#include <cstdio>
using namespace Eigen;
int main() {
    srand(1);
    Matrix3d a; a << 4, 1, 0, 1, 3, 1, 0, 1, 5;
    Matrix3d ref = Matrix3d(a) * Matrix3d(a);
    Matrix3d b = a; b = b * b;
    std::printf("A = A*A        差 %.3e\n", (b - ref).norm());

    MatrixXd x = MatrixXd::Random(4, 3);
    MatrixXd r = x;
    r.topRows(2) = MatrixXd(x.bottomRows(2));
    MatrixXd y = x;
    y.topRows(2) = y.bottomRows(2);
    std::printf("topRows(2)=bottomRows(2)  差 %.3e\n", (y - r).norm());

    MatrixXd u = MatrixXd::Random(4, 3);
    MatrixXd r2 = u;
    r2.middleRows(1, 2) = MatrixXd(u.topRows(2));
    MatrixXd v = u;
    v.middleRows(1, 2) = v.topRows(2);
    std::printf("middleRows(1,2)=topRows(2) 差 %.3e\n", (v - r2).norm());
    return 0;
}
