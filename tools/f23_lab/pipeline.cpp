// f23_lab/pipeline.cpp —— 一条真实的点云流水线,四个版本逐版加速
//
// 输入: 合成的厂房一角(地面 + 四面墙 + 两个货箱),N 个点,每个点 16 字节
// 三步: S1 感兴趣区过滤 → S2 体素降采样(0.05 m) → S3 用体素表算「封闭度」
//
// v0 朴素: 按值传 vector、push_back 不 reserve、体素表用 string key + 每格一个 vector
// v1 去拷贝: const& 传参、两处 reserve、key 改成整数打包
// v2 换容器: string key → uint64 打包 + 开放寻址 flat 表、去掉每格的 vector
// v3 预分配: 复用成员 buffer、表容量一次留足、S3 用一次装入的邻域数组
//
// 四版结果必须逐位相同: kept / voxels / sum_counts / coord_hash 全等,否则说明改坏了
//
// 编译: g++ -std=c++17 -O2 -pthread pipeline.cpp -o pipe && ./pipe
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <memory>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>

// ---------------------------------------------------------------- 数据

struct Point { float x, y, z, intensity; };

static const float VOX   = 0.05f;   // 体素边长 0.05 m
static const float Z_MIN = -0.50f;  // 地面下 0.5 m
static const float Z_MAX =  2.00f;
static const float R_MAX = 10.0f;   // 只关心 10 m 内

std::vector<Point> make_scene(std::size_t n) {
    std::mt19937 rng(20261214);
    std::uniform_real_distribution<float> u(-6.0f, 6.0f);
    std::normal_distribution<float> noise(0.0f, 0.01f);
    std::vector<Point> pts;
    pts.reserve(n);
    while (pts.size() < n) {
        float r = u(rng);
        float which = std::fabs(r) / 6.0f;          // 0 中心 → 1 边缘
        float x, y, z;
        if (which < 0.55f) {                        // 地面: 大片
            x = u(rng); y = u(rng); z = noise(rng);
        } else if (which < 0.90f) {                 // 墙: 贴边竖直
            float a = u(rng), h = u(rng) * 2.4f;
            x = 6.0f * ((a < 0.5f) ? -1.0f : 1.0f); y = u(rng); z = h;
            if (rng() % 2) { x = u(rng); y = 6.0f * ((a < 0.5f) ? -1.0f : 1.0f); }
        } else {                                    // 货箱: 两个 1.2 m 立方
            float bx = (rng() % 2) ? -2.5f : 1.8f, by = 1.2f;
            x = bx + u(rng) * 0.6f; y = by + u(rng) * 0.6f; z = 0.05f + u(rng) * 1.2f;
        }
        pts.push_back({x, y, z, 0.5f * (1.0f - which)});
    }
    return pts;
}

struct Result {
    std::size_t kept = 0, voxels = 0;
    std::uint64_t sum_counts = 0, sum_free = 0, coord_hash = 0;
    bool operator==(const Result& o) const {
        return kept == o.kept && voxels == o.voxels &&
               sum_counts == o.sum_counts && sum_free == o.sum_free &&
               coord_hash == o.coord_hash;
    }
};

static inline std::uint64_t hash_point(float x, float y, float z) {
    std::uint64_t k = static_cast<std::uint64_t>(std::lround(x * 1000.0f)) * 73856093ULL ^
                      static_cast<std::uint64_t>(std::lround(y * 1000.0f)) * 19349663ULL ^
                      static_cast<std::uint64_t>(std::lround(z * 1000.0f)) * 83492791ULL;
    return k;
}

// ---------------------------------------------------------------- v0 朴素

static std::string key3(std::int32_t ix, std::int32_t iy, std::int32_t iz) {
    char buf[32];
    std::snprintf(buf, sizeof buf, "%d_%d_%d", ix, iy, iz);
    return std::string(buf);                    // 每格 1 次堆分配 + 1 次格式化
}

Result run_v0(std::vector<Point> pts) {         // 按值: 进函数先复制一遍 16·N 字节
    std::vector<Point> roi;                     // 无 reserve
    for (const auto& p : pts) {
        if (p.z < Z_MIN || p.z > Z_MAX) continue;
        if (p.x * p.x + p.y * p.y > R_MAX * R_MAX) continue;
        roi.push_back(p);
    }

    std::unordered_map<std::string, std::vector<Point>> grid;
    for (const auto& p : roi) {
        grid[key3(static_cast<std::int32_t>(std::lround(p.x / VOX)),
                  static_cast<std::int32_t>(std::lround(p.y / VOX)),
                  static_cast<std::int32_t>(std::lround(p.z / VOX)))]
            .push_back(p);                       // 每格再一个 vector
    }

    std::vector<Point> kept;                     // 无 reserve
    for (const auto& kv : grid) kept.push_back(kv.second.front());

    Result r;
    r.kept = kept.size();
    r.voxels = grid.size();
    for (const auto& p : kept) r.coord_hash += hash_point(p.x, p.y, p.z);
    for (const auto& kv : grid) r.sum_counts += kv.second.size();

    for (const auto& p : kept) {                 // 封闭度: 6 邻格重造 6 个 string
        std::int32_t ix = static_cast<std::int32_t>(std::lround(p.x / VOX));
        std::int32_t iy = static_cast<std::int32_t>(std::lround(p.y / VOX));
        std::int32_t iz = static_cast<std::int32_t>(std::lround(p.z / VOX));
        std::size_t free_n = 0;
        for (int dx = -1; dx <= 1; ++dx)
            for (int dy = -1; dy <= 1; ++dy)
                if (!grid.count(key3(ix + dx, iy + dy, iz))) ++free_n;
        r.sum_free += free_n;
    }
    return r;
}

// ---------------------------------------------------------------- v1 去拷贝

static inline std::uint64_t key64(std::int32_t ix, std::int32_t iy, std::int32_t iz) {
    // 三个 21 位字段打包: 偏移到无符号,再移位拼起来。查表 0 次分配
    auto u = [](std::int32_t v) { return static_cast<std::uint64_t>(v + (1 << 20)) & 0x1FFFFFULL; };
    return (u(ix) << 42) | (u(iy) << 21) | u(iz);
}

// 64 位混合(splitmix64 的收尾三步):不做这一步,低位只由 iz 决定,表会退化成链表
static inline std::uint64_t mix64(std::uint64_t x) {
    x ^= x >> 33; x *= 0xff51afd7ed558ccdULL;
    x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL;
    x ^= x >> 33;
    return x;
}

Result run_v1(const std::vector<Point>& pts) {
    std::vector<Point> roi;
    roi.reserve(pts.size());                    // 上界已知,一次留足
    for (const auto& p : pts) {
        if (p.z < Z_MIN || p.z > Z_MAX) continue;
        if (p.x * p.x + p.y * p.y > R_MAX * R_MAX) continue;
        roi.push_back(p);
    }

    struct Cell { Point first; std::size_t count; };      // v1 仍留着整点,下一版才瘦身
    std::unordered_map<std::uint64_t, Cell> grid;
    grid.reserve(roi.size() / 2);               // 估个数,避免边插边 rehash
    for (const auto& p : roi) {
        std::uint64_t k = key64(static_cast<std::int32_t>(std::lround(p.x / VOX)),
                                static_cast<std::int32_t>(std::lround(p.y / VOX)),
                                static_cast<std::int32_t>(std::lround(p.z / VOX)));
        auto it = grid.find(k);
        if (it == grid.end()) grid.emplace(k, Cell{p, 1});
        else                  ++it->second.count;   // 只留第一个点,不存整格
    }

    Result r;
    r.kept = grid.size();
    r.voxels = grid.size();
    std::vector<Point> kept;
    kept.reserve(grid.size());
    for (const auto& kv : grid) {
        kept.push_back(kv.second.first);
        r.sum_counts += kv.second.count;
    }
    for (const auto& p : kept) r.coord_hash += hash_point(p.x, p.y, p.z);

    for (const auto& p : kept) {
        std::int32_t ix = static_cast<std::int32_t>(std::lround(p.x / VOX));
        std::int32_t iy = static_cast<std::int32_t>(std::lround(p.y / VOX));
        std::int32_t iz = static_cast<std::int32_t>(std::lround(p.z / VOX));
        std::size_t free_n = 0;
        for (int dx = -1; dx <= 1; ++dx)
            for (int dy = -1; dy <= 1; ++dy)
                if (!grid.count(key64(ix + dx, iy + dy, iz))) ++free_n;
        r.sum_free += free_n;
    }
    return r;
}

// ---------------------------------------------------------------- v2 换容器
// 开放寻址 flat 表: key 数组 + value 数组,线性探测。没有节点、没有指针追逐

class VoxelTable {
public:
    struct Cell { float x, y, z; std::uint32_t count; };   // 16 字节:刚好 1/4 条 cache line

    void reserve(std::size_t n) {              // 按「上界」留容量,负载因子 ≤ 0.5
        std::size_t cap = 8;
        while (cap < n * 2) cap <<= 1;
        keys_.assign(cap, 0); gens_.assign(cap, 0); cells_.assign(cap, Cell{});
        cap_ = cap; used_ = 0; gen_ = 1;
    }
    // 每帧复用:只把「世代号 +1」,不清数组 —— 这才是预分配该有的样子
    void reset_used() { ++gen_; used_ = 0; }

    Cell& upsert(std::uint64_t k, const Point& p, bool& created) {
        if ((used_ + 1) * 2 > cap_) grow();    // 忘了这行就是死循环:表满了 find 永远找不到空槽
        std::size_t i = mix64(k) & (cap_ - 1);
        while (live(i) && keys_[i] != k) i = (i + 1) & (cap_ - 1);
        if (!live(i)) {
            keys_[i] = k; gens_[i] = gen_; cells_[i] = Cell{p.x, p.y, p.z, 1}; ++used_; created = true;
        } else {
            created = false;
        }
        return cells_[i];
    }
    const Cell* find(std::uint64_t k) const {
        std::size_t i = mix64(k) & (cap_ - 1);
        while (live(i)) {
            if (keys_[i] == k) return &cells_[i];
            i = (i + 1) & (cap_ - 1);
        }
        return nullptr;
    }
    std::size_t size() const { return used_; }
    std::size_t used() const { return used_; }
    std::size_t cap() const { return cap_; }
    std::size_t grows() const { return grows_; }
    // 按槽位遍历:内存连续,只跳过本世代的空槽
    template <class F> void for_each(F f) const {
        for (std::size_t i = 0; i < cap_; ++i)
            if (live(i)) f(cells_[i]);
    }
private:
    bool live(std::size_t i) const { return gens_[i] == gen_; }
    void grow() {                              // 容量翻倍,把老槽重新放进去
        std::vector<std::uint64_t> ok; std::vector<std::uint32_t> og;
        std::vector<Cell> oc;
        ok.swap(keys_); og.swap(gens_); oc.swap(cells_);
        cap_ <<= 1; ++grows_;
        keys_.assign(cap_, 0); gens_.assign(cap_, 0); cells_.assign(cap_, Cell{});
        std::size_t old_used = used_;
        used_ = 0;
        for (std::size_t j = 0; j < ok.size(); ++j) {
            if (og[j] != gen_) continue;
            std::size_t i = mix64(ok[j]) & (cap_ - 1);
            while (live(i) && keys_[i] != ok[j]) i = (i + 1) & (cap_ - 1);
            keys_[i] = ok[j]; gens_[i] = gen_; cells_[i] = oc[j]; ++used_;
        }
        (void)old_used;
    }
    std::vector<std::uint64_t> keys_;
    std::vector<std::uint32_t> gens_;
    std::vector<Cell> cells_;
    std::size_t cap_ = 0, used_ = 0, grows_ = 0;
    std::uint32_t gen_ = 1;
};

Result run_v2(const std::vector<Point>& pts) {
    std::vector<Point> roi;
    roi.reserve(pts.size());
    for (const auto& p : pts) {
        if (p.z < Z_MIN || p.z > Z_MAX) continue;
        if (p.x * p.x + p.y * p.y > R_MAX * R_MAX) continue;
        roi.push_back(p);
    }

    VoxelTable grid;
    grid.reserve(roi.size() / 2);          // 估:两点一格,真不够还有 grow 兜底
    for (const auto& p : roi) {
        bool created;
        auto& c = grid.upsert(key64(static_cast<std::int32_t>(std::lround(p.x / VOX)),
                                    static_cast<std::int32_t>(std::lround(p.y / VOX)),
                                    static_cast<std::int32_t>(std::lround(p.z / VOX))), p, created);
        if (!created) ++c.count;
    }

    Result r;
    r.kept = grid.size();
    r.voxels = grid.size();
    std::vector<Point> kept;
    kept.reserve(grid.size());
    grid.for_each([&](const VoxelTable::Cell& c) {
        kept.push_back(Point{c.x, c.y, c.z, 0.0f});
        r.sum_counts += c.count;
    });
    for (const auto& p : kept) r.coord_hash += hash_point(p.x, p.y, p.z);

    for (const auto& p : kept) {
        std::int32_t ix = static_cast<std::int32_t>(std::lround(p.x / VOX));
        std::int32_t iy = static_cast<std::int32_t>(std::lround(p.y / VOX));
        std::int32_t iz = static_cast<std::int32_t>(std::lround(p.z / VOX));
        std::size_t free_n = 0;
        for (int dx = -1; dx <= 1; ++dx)
            for (int dy = -1; dy <= 1; ++dy)
                if (!grid.find(key64(ix + dx, iy + dy, iz))) ++free_n;
        r.sum_free += free_n;
    }
    return r;
}

// ---------------------------------------------------------------- v3 预分配
// 把 roi 与 kept 变成成员 buffer: 一次分配、之后每帧只 clear;表容量按最大帧留足

class Pipeline {
public:
    explicit Pipeline(std::size_t max_points) : roi_(max_points), kept_(max_points) {
        grid_.reserve(max_points / 2);
    }
    Result run(const std::vector<Point>& pts) {
        roi_.clear();                            // clear 不还内存,下一帧不重新 mmap
        for (const auto& p : pts) {
            if (p.z < Z_MIN || p.z > Z_MAX) continue;
            if (p.x * p.x + p.y * p.y > R_MAX * R_MAX) continue;
            roi_.push_back(p);
        }
        grid_.reset_used();                      // 键清空,容量留着
        for (const auto& p : roi_) {
            bool created;
            auto& c = grid_.upsert(key64(static_cast<std::int32_t>(std::lround(p.x / VOX)),
                                        static_cast<std::int32_t>(std::lround(p.y / VOX)),
                                        static_cast<std::int32_t>(std::lround(p.z / VOX))), p, created);
            if (!created) ++c.count;
        }

        Result r;
        r.kept = r.voxels = grid_.used();
        kept_.clear();
        grid_.for_each([&](const VoxelTable::Cell& c) {
            kept_.push_back(Point{c.x, c.y, c.z, 0.0f});
            r.sum_counts += c.count;
        });
        for (const auto& p : kept_) r.coord_hash += hash_point(p.x, p.y, p.z);

        // S3: 邻域键一次算好,9 次查找里只算 2 次新键(±1 的偏移)
        for (const auto& p : kept_) {
            std::uint64_t base[3];
            base[0] = key64(static_cast<std::int32_t>(std::lround(p.x / VOX)),
                            static_cast<std::int32_t>(std::lround(p.y / VOX)),
                            static_cast<std::int32_t>(std::lround(p.z / VOX)));
            std::size_t free_n = 0;
            for (int dy = -1; dy <= 1; ++dy)
                for (int dx = -1; dx <= 1; ++dx) {
                    std::uint64_t k = shift_key(base[0], dx, dy);
                    if (!grid_.find(k)) ++free_n;
                }
            r.sum_free += free_n;
        }
        return r;
    }
private:
    // 键的 ±1 偏移直接在打包好的位上做增量:不必再拆成整数三元组
    static inline std::uint64_t bump(std::uint64_t field, int d) {
        // 字段里存的已经是「值 + 2^20」,做 ±1 就直接在字段上加减
        return static_cast<std::uint64_t>(static_cast<std::int64_t>(field) + d) & 0x1FFFFFULL;
    }
    static inline std::uint64_t shift_key(std::uint64_t k, int dx, int dy) {
        std::uint64_t fx = bump((k >> 42) & 0x1FFFFFULL, dx);
        std::uint64_t fy = bump((k >> 21) & 0x1FFFFFULL, dy);
        return (fx << 42) | (fy << 21) | (k & 0x1FFFFFULL);
    }
    std::vector<Point> roi_, kept_;
    VoxelTable grid_;
};

// ---------------------------------------------------------------- 计时

template <class F>
double timeit(F&& f, int rounds = 7) {
    std::vector<double> t;
    for (int r = 0; r < rounds; ++r) {
        auto t0 = std::chrono::steady_clock::now();
        f();
        auto t1 = std::chrono::steady_clock::now();
        t.push_back(std::chrono::duration<double, std::milli>(t1 - t0).count());
    }
    std::sort(t.begin(), t.end());
    return t.front();                            // 取最小值:2 核云主机上「最快的一次」才是不被邻居干扰的那次
}

int main(int argc, char** argv) {
    std::size_t n = (argc > 1) ? std::strtoull(argv[1], nullptr, 10) : 500000;
    auto pts = make_scene(n);
    std::printf("点数 %zu,输入 %.1f MB\n", pts.size(), pts.size() * sizeof(Point) / 1e6);

    Result r0 = run_v0(pts);
    double t0 = timeit([&] { r0 = run_v0(pts); });
    std::printf("[v0 朴素] %7.2f ms  kept=%zu voxels=%zu\n", t0, r0.kept, r0.voxels);

    Result r1 = run_v1(pts);
    double t1 = timeit([&] { r1 = run_v1(pts); });
    std::printf("[v1 去拷贝] %7.2f ms  kept=%zu voxels=%zu  (×%.2f vs v0)\n",
                t1, r1.kept, r1.voxels, t0 / t1);

    Result r2 = run_v2(pts);
    double t2 = timeit([&] { r2 = run_v2(pts); });
    std::printf("[v2 换容器] %7.2f ms  kept=%zu voxels=%zu  (×%.2f vs v1)\n",
                t2, r2.kept, r2.voxels, t1 / t2);

    Pipeline pipe(n);
    Result r3 = pipe.run(pts);
    double t3 = timeit([&] { r3 = pipe.run(pts); });
    std::printf("[v3 预分配] %7.2f ms  kept=%zu voxels=%zu  (×%.2f vs v2, 总 ×%.2f vs v0)\n",
                t3, r3.kept, r3.voxels, t2 / t3, t0 / t3);

    for (const auto& [nm, r] : {std::pair{"v0", r0}, {"v1", r1}, {"v2", r2}, {"v3", r3}})
        std::printf("  %s: kept=%zu voxels=%zu counts=%llu free=%llu coord=%llu\n", nm, r.kept, r.voxels,
                    (unsigned long long)r.sum_counts, (unsigned long long)r.sum_free,
                    (unsigned long long)r.coord_hash);
    bool same = (r0 == r1) && (r1 == r2) && (r2 == r3);
    std::printf("结果一致: %s\n", same ? "是(四版逐位相同)" : "否 —— 有改错的版本");
    std::printf("校验和: kept=%zu voxels=%zu counts=%llu free=%llu coord=%llu\n",
                r3.kept, r3.voxels,
                (unsigned long long)r3.sum_counts, (unsigned long long)r3.sum_free,
                (unsigned long long)r3.coord_hash);
    return same ? 0 : 1;
}
