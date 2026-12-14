// 07_strict_alias.cpp —— 严格别名规则:reinterpret_cast 读错值的真凶
// 编译两次:
//   g++ -std=c++20 -O2 07_strict_alias.cpp -o /tmp/sa2 && /tmp/sa2
//   g++ -std=c++20 -O2 -fno-strict-aliasing 07_strict_alias.cpp -o /tmp/sa2n && /tmp/sa2n
//
// 规则:一个对象只能通过它的"真实类型"或 char/unsigned char/std::byte 访问。
//      把 float* 当 int* 读,违反规则;编译器有权认为两个指针永不指向同一块内存,
//      于是把"写完立刻读"重排掉。

#include <cstdint>
#include <cstdio>
#include <cstring>

static void alias_read() {
    float f = 1.0f;
    // 违反严格别名:用 int* 访问 float 对象
    int bits = *reinterpret_cast<int*>(&f);
    printf("  reinterpret_cast 读 float 的位模式 = 0x%08x\n", (unsigned)bits);
    printf("  正确值应为 0x3f800000\n");
}

// 危险场景:编译器缓存了 old 值,认为 *out 与 *in 不同址
static void copy_loop(int* out, const int* in, size_t n) {
    for (size_t i = 0; i < n; ++i) out[i] = in[i];
}

static void memcpy_read() {
    float f = 1.0f;
    int bits;
    std::memcpy(&bits, &f, sizeof bits);     // 唯一合法的"重解释"
    printf("  memcpy 读 float 的位模式     = 0x%08x\n", (unsigned)bits);
}

// 真实项目里的样子:把结构体首地址当字节流发出去(合法)
struct Pose2D { double x, y, theta; };

int main() {
    printf("== 一、float 当 int 读 ==\n");
    alias_read();
    memcpy_read();

    printf("\n== 二、结构体按字节发走(合法做法) ==\n");
    Pose2D p{1.0, 2.0, 0.5};
    unsigned char buf[sizeof(Pose2D)];
    std::memcpy(buf, &p, sizeof p);
    printf("  sizeof(Pose2D)=%zu,前 8 字节 = ", sizeof(Pose2D));
    for (int i = 0; i < 8; ++i) printf("%02x", buf[i]);
    printf("  (1.0 的 double 小端表示 = 000000000000f03f)\n");

    printf("\n== 三、什么时候真的会被优化器咬 ==\n");
    int arr[4] = {1, 2, 3, 4};
    int* pi = arr;
    float* pf = reinterpret_cast<float*>(pi);
    printf("  同址不同型: %p vs %p,%s\n", (void*)pi, (void*)pf,
           "编译器可以假设它们不会互相影响");
    copy_loop(arr, arr, 0);
    (void)pf;

    printf("\n== 四、合法通道 ==\n"
           "  1 memcpy / std::bit_cast —— 读位模式\n"
           "  2 char* / unsigned char* / std::byte* —— 看字节\n"
           "  3 union 的类型双关:在 C++ 里仍是 UB(只在 C 里允许)\n"
           "  4 需要跨类型访问时,把 -fno-strict-aliasing 加进编译选项并写注释说明原因\n");
    return 0;
}