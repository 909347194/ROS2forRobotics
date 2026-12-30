// 26 讲（小林 C++ 面试题速答）引用的 sizeof / 布局常识实测
#include <cstdio>
#include <memory>
#include <string>
#include <vector>

struct Empty {};
struct EmptyCtor { EmptyCtor() {} };
struct Poly { virtual ~Poly() {} };
struct PolyInt { virtual ~PolyInt() {} int x; };
struct S { char c; int i; double d; };
union U { int i; double d; char buf[9]; };
struct OnlyStatic { static int n; };
int OnlyStatic::n = 0;

int main() {
    std::printf("Empty=%zu EmptyCtor=%zu\n", sizeof(Empty), sizeof(EmptyCtor));
    std::printf("Poly=%zu PolyInt=%zu\n", sizeof(Poly), sizeof(PolyInt));
    std::printf("S=%zu U=%zu OnlyStatic=%zu\n", sizeof(S), sizeof(U), sizeof(OnlyStatic));
    std::printf("align: char=%zu int=%zu double=%zu S=%zu\n",
                alignof(char), alignof(int), alignof(double), alignof(S));
    std::printf("bool=%zu (1==1)=%zu\n", sizeof(bool), sizeof(1 == 1));
    std::printf("string=%zu shared_ptr=%zu unique_ptr=%zu weak_ptr=%zu\n",
                sizeof(std::string), sizeof(std::shared_ptr<int>),
                sizeof(std::unique_ptr<int>), sizeof(std::weak_ptr<int>));
    int cap = 0;
    std::vector<int> v;
    std::printf("capacity:");
    for (int i = 0; i < 17; ++i) {
        v.push_back(i);
        if ((int)v.capacity() != cap) { cap = (int)v.capacity(); std::printf(" %d", cap); }
    }
    std::printf("\n");
    auto l0 = [] {};
    int k = 2;
    auto l1 = [k](int a) { return a + k; };
    std::printf("lambda0=%zu lambda1=%zu\n", sizeof(l0), sizeof(l1));
    return 0;
}
