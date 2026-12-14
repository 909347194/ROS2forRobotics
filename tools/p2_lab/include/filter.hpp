// P2 滤波器：一个抽象基类 + 两个实现，调用方只认基类指针
#pragma once

#include <cstddef>
#include <deque>
#include <memory>
#include <string>

namespace odomlab {

// 抽象基类：push 进一个轮速，吐出滤波后的轮速
class Filter {
 public:
  virtual ~Filter() = default;
  virtual double push(double v) = 0;
  virtual const char* name() const = 0;
};

// 一阶低通（指数滑动平均）：y = alpha*x + (1-alpha)*y_prev
class LowPass : public Filter {
 public:
  explicit LowPass(double alpha) : alpha_(alpha) {}
  double push(double v) override {
    y_ = has_ ? alpha_ * v + (1.0 - alpha_) * y_ : v;
    has_ = true;
    return y_;
  }
  const char* name() const override { return "ema"; }

 private:
  double alpha_;
  double y_ = 0.0;
  bool has_ = false;
};

// 滑动窗口均值：窗口里放满 n 个就挤掉最老的
class MovingAverage : public Filter {
 public:
  explicit MovingAverage(std::size_t n) : n_(n) {}
  double push(double v) override;
  const char* name() const override { return "ma"; }

 private:
  std::size_t n_;
  std::deque<double> buf_;
  double sum_ = 0.0;
};

// 工厂：字符串 -> 具体滤波器。返回 unique_ptr，谁创建谁负责销毁
//   "raw"     -> nullptr（不滤波）
//   "ema:0.15"-> LowPass(0.15)
//   "ma:5"    -> MovingAverage(5)
std::unique_ptr<Filter> make_filter(const std::string& spec);

}  // namespace odomlab
