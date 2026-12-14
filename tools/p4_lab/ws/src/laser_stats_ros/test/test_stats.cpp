// 库函数的单元测试：不启动 ROS、不读文件，纯计算
#include <gtest/gtest.h>

#include <limits>
#include <vector>

#include <laserlib/stats.hpp>

TEST(LaserLib, ValidRangeRules) {
  EXPECT_TRUE(laserlib::is_valid(1.0f, 0.12f, 8.0f));
  EXPECT_FALSE(laserlib::is_valid(0.0f, 0.12f, 8.0f));      // 掉线
  EXPECT_FALSE(laserlib::is_valid(0.05f, 0.12f, 8.0f));     // 贴脸，小于 range_min
  EXPECT_FALSE(laserlib::is_valid(9.0f, 0.12f, 8.0f));      // 超量程
  EXPECT_FALSE(laserlib::is_valid(std::numeric_limits<float>::infinity(), 0.12f, 8.0f));
  EXPECT_FALSE(laserlib::is_valid(std::numeric_limits<float>::quiet_NaN(), 0.12f, 8.0f));
}

TEST(LaserLib, StatsOnHandMadeScan) {
  // 4 束：1.0 / 0.0 / inf / 3.0 —— 有效 2 束，最近 1.0 @ 0°
  const std::vector<float> ranges = {
      1.0f, 0.0f, std::numeric_limits<float>::infinity(), 3.0f};
  const laserlib::ScanStats st = laserlib::compute_stats(ranges, -90.0f, 1.0f, 0.12f, 8.0f);

  EXPECT_EQ(st.total, 4);
  EXPECT_EQ(st.valid, 2);
  EXPECT_EQ(st.dropped_zero, 1);
  EXPECT_EQ(st.dropped_far, 1);
  EXPECT_FLOAT_EQ(st.min_range, 1.0f);
  EXPECT_FLOAT_EQ(st.min_angle_deg, -90.0f);   // 第 0 束
  EXPECT_FLOAT_EQ(st.mean_range, 2.0f);
}

TEST(LaserLib, HistogramPutsLastBinRight) {
  // 4 格铺 [0,8) -> 每格 2 m：0.5 落第 0 格，2.5 落第 1 格，7.99 落第 3 格
  const std::vector<float> ranges = {0.5f, 2.5f, 2.5f, 7.99f};
  const std::vector<int> h = laserlib::histogram(ranges, 0.12f, 8.0f, 4, 0.0f, 8.0f);
  ASSERT_EQ(h.size(), 4u);
  EXPECT_EQ(h[0], 1);
  EXPECT_EQ(h[1], 2);
  EXPECT_EQ(h[2], 0);
  EXPECT_EQ(h[3], 1);   // 7.99 落在最后一格（右闭，不会越界）
}
