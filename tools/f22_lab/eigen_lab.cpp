// F22 实测：Eigen 的六个真实行为（本机可复现）
// 编译：g++ -std=c++17 -O2 -I /tmp/eigen34 eigen_lab.cpp -o lab
#include <Eigen/Dense>
#include <Eigen/Geometry>
#include <chrono>
#include <cstdio>
#include <cmath>
#include <vector>
#include <algorithm>

using namespace Eigen;
using Clock = std::chrono::steady_clock;
static double ms(Clock::time_point a, Clock::time_point b) {
    return std::chrono::duration<double, std::milli>(b - a).count();
}
template <class F> static double bench(F f, int reps = 5) {
    std::vector<double> v;
    for (int r = 0; r < reps; ++r) {
        auto t0 = Clock::now();
        f();
        v.push_back(ms(t0, Clock::now()));
    }
    std::sort(v.begin(), v.end());
    return v[v.size() / 2];
}
static volatile double g_sink = 0.0;

int main() {
    std::printf("=== F22 实测（Eigen 3.4.0 · g++ -O2 · 2 核 Xeon）===\n");

    // ------------------------------------------------ A 遍历顺序
    {
        const int N = 2000;
        MatrixXd m = MatrixXd::Random(N, N);
        double t_row = bench([&] {
            double s = 0;
            for (int i = 0; i < N; ++i)
                for (int j = 0; j < N; ++j) s += m(i, j);
            g_sink = s;
        }, 3);
        double t_col = bench([&] {
            double s = 0;
            for (int j = 0; j < N; ++j)
                for (int i = 0; i < N; ++i) s += m(i, j);
            g_sink = s;
        }, 3);
        Matrix<double, Dynamic, Dynamic, RowMajor> mr = m;
        double t_rm = bench([&] {
            double s = 0;
            for (int i = 0; i < N; ++i)
                for (int j = 0; j < N; ++j) s += mr(i, j);
            g_sink = s;
        }, 3);
        std::printf("\n[A] 2000x2000 求和，只换循环顺序（MatrixXd 默认列优先）\n");
        std::printf("    i 外 j 内（跨列跳 16 KB） %8.2f ms\n", t_row);
        std::printf("    j 外 i 内（连续访存）     %8.2f ms\n", t_col);
        std::printf("    换成 RowMajor 再按行遍历   %8.2f ms\n", t_rm);
        std::printf("    倍率 %.1fx\n", t_row / t_col);
    }

    // ------------------------------------------------ B auto 与表达式模板
    {
        MatrixXd A = MatrixXd::Random(200, 200);
        VectorXd x = VectorXd::Random(200);
        VectorXd b = VectorXd::Random(200);
        auto expr = A * x - b;                 // 只是表达式，没有计算
        double t_expr = bench([&] {
            double s = 0;
            for (int k = 0; k < 500; ++k) s += expr.norm();
            g_sink = s;
        }, 3);
        VectorXd r = A * x - b;                // 物化
        double t_mat = bench([&] {
            double s = 0;
            for (int k = 0; k < 500; ++k) s += r.norm();
            g_sink = s;
        }, 3);
        std::printf("\n[B] auto r = A*x - b 后连续取范数 500 次（r 未物化）\n");
        std::printf("    auto 表达式  %8.3f ms   每次重算 200x200 乘加\n", t_expr);
        std::printf("    VectorXd r   %8.3f ms   只做 200 次平方\n", t_mat);
        std::printf("    倍率 %.0fx\n", t_expr / t_mat);
    }

    // ------------------------------------------------ C 别名
    {
        Matrix3d m;
        m << 1, 2, 3, 4, 5, 6, 7, 8, 9;
        Matrix3d ref = m.transpose();
        Matrix3d m2 = m;
        m2.transposeInPlace();
        Matrix3d m3 = m;
        m3 = m3.transpose().eval();
        Matrix3d a;
        a << 4, 1, 0, 1, 3, 1, 0, 1, 5;
        Matrix3d a_ref = Matrix3d(a) * Matrix3d(a);
        Matrix3d a1 = a;
        a1 = a1 * a1;                     // 乘积：Eigen 内部先落临时
        MatrixXd u = MatrixXd::Random(4, 3);
        MatrixXd u_ref = u;
        u_ref.middleRows(1, 2) = MatrixXd(u.topRows(2));
        MatrixXd u_bad = u;
        u_bad.middleRows(1, 2) = u_bad.topRows(2);   // 块重叠，无 eval
        MatrixXd u_ok = u;
        u_ok.middleRows(1, 2) = u_ok.topRows(2).eval();
        std::printf("\n[C] 别名：Eigen 兜住哪些，兜不住哪些\n");
        std::printf("    m = m.transpose().eval()        差 %.1e（不 eval 触发断言，见 alias_demo）\n",
                    (m3 - ref).norm());
        std::printf("    transposeInPlace()              差 %.1e\n", (m2 - ref).norm());
        std::printf("    A = A*A（不 eval）              差 %.1e（乘积内部有临时，安全）\n",
                    (a1 - a_ref).norm());
        std::printf("    middleRows(1,2) = topRows(2)    差 %.1e（块重叠，静默错）\n",
                    (u_bad - u_ref).norm());
        std::printf("    …改成 .eval()                   差 %.1e\n", (u_ok - u_ref).norm());
    }

    // ------------------------------------------------ D 四元数
    {
        const int N = 100000;
        Quaterniond step(AngleAxisd(0.01, Vector3d(1, 2, 3).normalized()));
        Quaterniond q(1, 0, 0, 0);
        for (int i = 0; i < N; ++i) q = q * step;
        Quaterniond q2(1, 0, 0, 0);
        for (int i = 0; i < N; ++i) {
            q2 = q2 * step;
            if ((i + 1) % 1000 == 0) q2.normalize();
        }
        Quaternionf qf(1, 0, 0, 0);
        Quaternionf stepf(AngleAxisf(0.01f, Vector3f(1, 2, 3).normalized()));
        for (int i = 0; i < N; ++i) qf = qf * stepf;

        std::printf("\n[D] 以 0.01 rad/步复合 10 万次（累计 1000 rad）\n");
        std::printf("    double 不归一：|q| - 1 = %.2e\n", q.norm() - 1.0);
        std::printf("    double 每 1000 步归一：|q| - 1 = %.2e\n", q2.norm() - 1.0);
        std::printf("    同条件 float 不归一：|q| - 1 = %.2e\n", double(qf.norm()) - 1.0);

        Quaterniond uq(AngleAxisd(0.5, Vector3d::UnitZ()));
        Quaterniond dirty = uq;
        dirty.coeffs() *= 1.01;                 // |q| = 1.01，来自消息或未归一的平均
        Vector3d p(1.0, 0.0, 0.0);
        double len_dirty = (dirty.toRotationMatrix() * p).norm();
        double len_clean = (dirty.normalized().toRotationMatrix() * p).norm();
        std::printf("    |q| = 1.01 直接转矩阵：1 m 的点变成 %.4f m（放大 %.1f%%），det = %.4f\n",
                    len_dirty, (len_dirty - 1) * 100,
                    dirty.toRotationMatrix().determinant());
        std::printf("    先归一化再转矩阵：%.4f m，det = %.4f\n",
                    len_clean, dirty.normalized().toRotationMatrix().determinant());
        std::printf("    后果不是「转错角度」，而是整段位姿被等比例放大\n");
    }

    // ------------------------------------------------ E 往返与正交性
    {
        Quaterniond q(AngleAxisd(0.7, Vector3d(1, 2, 3).normalized()));
        Matrix3d R = q.toRotationMatrix();
        Quaterniond q_back(R);
        std::printf("\n[E] 表示之间的误差\n");
        std::printf("    q -> R -> q 单次往返：|q - q_back| = %.1e\n",
                    (q.coeffs() - q_back.coeffs()).norm());
        Matrix3d acc = Matrix3d::Identity();
        Matrix3d step = AngleAxisd(0.01, Vector3d(1, 2, 3).normalized()).toRotationMatrix();
        for (int i = 0; i < 100000; ++i) acc = acc * step;
        Matrix3f accf = Matrix3f::Identity();
        Matrix3f stepf = AngleAxisf(0.01f, Vector3f(1, 2, 3).normalized()).toRotationMatrix();
        for (int i = 0; i < 100000; ++i) accf = accf * stepf;
        std::printf("    矩阵复合 10 万次 det - 1：double %.1e / float %.1e\n",
                    acc.determinant() - 1.0, double(accf.determinant()) - 1.0);
        std::printf("    矩阵复合 10 万次 |R^T R - I|：double %.1e / float %.1e\n",
                    (acc.transpose() * acc - Matrix3d::Identity()).norm(),
                    double((accf.transpose() * accf - Matrix3f::Identity()).norm()));
    }

    // ------------------------------------------------ F 求逆与分解
    {
        const int N = 6;
        MatrixXd H(N, N);
        for (int i = 0; i < N; ++i)
            for (int j = 0; j < N; ++j) H(i, j) = 1.0 / (i + j + 1);
        VectorXd xt(N);
        for (int i = 0; i < N; ++i) xt(i) = i + 1;
        VectorXd y = H * xt;
        VectorXd x_norm = (H.transpose() * H).ldlt().solve(H.transpose() * y);
        VectorXd x_qr = H.colPivHouseholderQr().solve(y);
        VectorXd x_inv = H.inverse() * y;
        std::printf("\n[F] Hilbert 6x6，真解 1..6，三种解法\n");
        std::printf("    正规方程 + LDLT   误差 %.1e\n", (x_norm - xt).norm());
        std::printf("    列主元 QR         误差 %.1e\n", (x_qr - xt).norm());
        std::printf("    显式求逆          误差 %.1e\n", (x_inv - xt).norm());
        std::printf("    条件数（1-范数）  %.1e\n", H.norm() * H.inverse().norm());

        Matrix4d M4 = Matrix4d::Random();
        double t_inv = bench([&] {
            Matrix4d X = M4;
            for (int k = 0; k < 2000; ++k) X = X.inverse().eval();
            g_sink = X(0, 0);
        }, 3);
        double t_solve = bench([&] {
            Matrix4d X = M4;
            Vector4d b4 = Vector4d::Random();
            for (int k = 0; k < 2000; ++k) b4 = X.partialPivLu().solve(b4);
            g_sink = b4(0);
        }, 3);
        std::printf("    4x4 求逆 2000 次 %.3f ms；partialPivLu().solve 2000 次 %.3f ms\n",
                    t_inv, t_solve);
    }

    // ------------------------------------------------ G 固定 vs 动态
    {
        const int N = 1000000;
        Vector3d axis = Vector3d(1, 2, 3).normalized();
        Isometry3d dIso(AngleAxisd(1e-3, axis));
        double t_iso = bench([&] {
            Isometry3d a = Isometry3d::Identity();
            for (int i = 0; i < N; ++i) a = a * dIso;
            g_sink = a(0, 3);
        }, 3);
        Matrix4d d4 = dIso.matrix();
        double t_m4 = bench([&] {
            Matrix4d a = Matrix4d::Identity();
            for (int i = 0; i < N; ++i) a = a * d4;
            g_sink = a(0, 0);
        }, 3);
        MatrixXd md = Matrix4d::Identity();
        MatrixXd dd = d4;
        double t_md = bench([&] {
            MatrixXd a = md;
            for (int i = 0; i < N; ++i) a = a * dd;
            g_sink = a(0, 0);
        }, 3);
        std::printf("\n[G] 复合 100 万次：4x4 位姿\n");
        std::printf("    Isometry3d      %8.2f ms（3x3 + t）\n", t_iso);
        std::printf("    Matrix4d        %8.2f ms（4x4）\n", t_m4);
        std::printf("    MatrixXd(4,4)   %8.2f ms（每次堆分配）\n", t_md);
        std::printf("    动态/固定 倍率 %.1fx；Matrix4d / Isometry3d 倍率 %.1fx\n",
                    t_md / t_iso, t_m4 / t_iso);
    }

    // ------------------------------------------------ H Map
    {
        const int R = 1000, C = 1000;
        std::vector<double> buf(R * C, 1.0);
        Map<MatrixXd> view(buf.data(), R, C);
        bool no_copy = (view.data() == buf.data());
        double t_bind = bench([&] {
            Map<MatrixXd> v2(buf.data(), R, C);
            g_sink = v2(0, 0);
        }, 5);
        double t_copy = bench([&] {
            MatrixXd c = view;
            g_sink = c(0, 0);
        }, 5);
        std::printf("\n[H] Map 绑定外部缓冲（1000x1000 = 8 MB）\n");
        std::printf("    view.data() == buf  %s\n", no_copy ? "true（零拷贝）" : "false");
        std::printf("    构造 Map            %8.4f ms（只记指针与步长）\n", t_bind);
        std::printf("    MatrixXd copy = view %8.4f ms（真搬 8 MB）\n", t_copy);
    }

    // ------------------------------------------------ I 旋转平均
    {
        Quaterniond a(AngleAxisd(0.4, Vector3d::UnitZ()));
        Quaterniond b(AngleAxisd(-0.4, Vector3d::UnitZ()));
        Quaterniond q_lin(a.coeffs() + b.coeffs());
        std::printf("\n[I] 旋转平均：分量相加必须归一\n");
        std::printf("    +0.4 与 -0.4 rad 直接相加：|q| = %.6f（角度 %.1e rad，没错）\n",
                    q_lin.norm(), AngleAxisd(q_lin.normalized()).angle());
        Quaterniond c1(AngleAxisd(0.4, Vector3d::UnitZ()));
        Quaterniond c2(AngleAxisd(3.6, Vector3d::UnitZ()));
        Quaterniond naive(c1.coeffs() + c2.coeffs());
        naive.normalize();
        Quaterniond flipped = c2;
        if (c1.dot(flipped) < 0) flipped.coeffs() *= -1;
        Quaterniond aligned(c1.coeffs() + flipped.coeffs());
        aligned.normalize();
        std::printf("    0.4 与 3.6 rad（差 3.2 > pi）：直接平均 %.3f rad；对齐半球 %.3f rad\n",
                    AngleAxisd(naive).angle(), AngleAxisd(aligned).angle());
        std::printf("    短路径应该是 (0.4 + 3.6 - 2pi)/2 = %.3f rad\n",
                    (0.4 + 3.6 - 2 * M_PI) / 2);
    }
    std::printf("\n[注] 每项取 5 次运行中位；绝对值随 CPU 频率浮动，倍率更稳。\n");
    return 0;
}
