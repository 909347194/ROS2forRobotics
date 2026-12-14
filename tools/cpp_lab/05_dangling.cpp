// 05_dangling.cpp —— 悬垂引用/指针的四种来源(逐个跑,方便 ASan 干净地报)
// 编译:
//   g++ -std=c++20 -O1 -g -fsanitize=address 05_dangling.cpp -o /tmp/d
// 运行:
//   ASAN_OPTIONS=detect_stack_use_after_return=1 /tmp/d 1
//   ASAN_OPTIONS=detect_stack_use_after_return=1 /tmp/d 2
//   ASAN_OPTIONS=detect_stack_use_after_return=1 /tmp/d 3
//   /tmp/d 4
// 每次只做一件事:一个进程里连着做四件,ASan 在第一个错误处就终止,
// 后面的错误你就看不到了。

#include <cstdio>
#include <cstring>
#include <functional>
#include <memory>
#include <string>
#include <string_view>
#include <vector>

// ① 返回局部对象的引用
const std::string& local_ref() {
    std::string s = "局部字符串,函数一返回就没了";
    return s;
}

// ② 对象已 delete,引用还留着(堆上,ASan 必抓)
const std::string& freed_ref() {
    auto p = std::make_unique<std::string>("堆上的字符串");
    return *p;                      // p 在这里析构 → 对象已释放
}

// ③ lambda 按引用捕获,却活过了被捕获的变量
std::function<int()> escape_lambda() {
    int counter = 42;
    return [&counter] { return counter; };
}

// ④ string_view 只是指针 + 长度,被指对象死了它不知道
std::string_view sv_from_temp() {
    std::string tmp = "临时 string 的内容,共 26 个字节左右";
    return tmp;
}

// ⑤ 容器扩容后旧引用失效
void vector_realloc() {
    std::vector<int> v{1, 2, 3};
    const int& first = v[0];
    void* before = (void*)v.data();
    for (int i = 0; i < 100; ++i) v.push_back(i);
    printf("  v.data() %p -> %p(缓冲区搬过家)\n", before, (void*)v.data());
    printf("  旧引用读到的值 = %d(内存已不属于你)\n", first);
}

int main(int argc, char** argv) {
    setvbuf(stdout, nullptr, _IONBF, 0);
    int which = (argc > 1) ? std::atoi(argv[1]) : 0;

    if (which == 1 || which == 0) {
        printf("== ① 返回局部引用 ==\n");
        const std::string& r = local_ref();
        printf("  读 size -> %zu\n", r.size());
    }
    if (which == 2 || which == 0) {
        printf("\n== ② 引用指向已释放的对象 ==\n");
        const std::string& r = freed_ref();
        printf("  读内容 -> %s\n", r.c_str());
    }
    if (which == 3 || which == 0) {
        printf("\n== ③ lambda 捕获引用后逃逸 ==\n");
        auto fn = escape_lambda();
        printf("  fn() = %d\n", fn());
    }
    if (which == 4 || which == 0) {
        printf("\n== ④ string_view 指向临时 ==\n");
        std::string_view sv = sv_from_temp();
        printf("  size=%zu,首字符=%c\n", sv.size(), sv.empty() ? '?' : sv[0]);
    }
    if (which == 5 || which == 0) {
        printf("\n== ⑤ 容器扩容使引用失效 ==\n");
        vector_realloc();
    }

    printf("\n四条对策:\n"
           "  1 不要返回\"引用到局部\";要返回就按值返回,靠 RVO,零拷贝\n"
           "  2 共享所有权用 shared_ptr,不要用\"引用 + 猜生命周期\"\n"
           "  3 lambda 要活过作用域就按值捕获,或把数据放 shared_ptr 里\n"
           "  4 string_view / span 只在\"被指对象确定活得更久\"时用\n");
    return 0;
}