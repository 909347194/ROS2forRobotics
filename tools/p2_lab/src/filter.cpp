#include "filter.hpp"

#include <stdexcept>

namespace odomlab {

double MovingAverage::push(double v) {
  buf_.push_back(v);
  sum_ += v;
  if (buf_.size() > n_) {
    sum_ -= buf_.front();
    buf_.pop_front();
  }
  return sum_ / static_cast<double>(buf_.size());
}

std::unique_ptr<Filter> make_filter(const std::string& spec) {
  if (spec == "raw" || spec.empty()) return nullptr;

  const std::size_t colon = spec.find(':');
  if (colon == std::string::npos) {
    throw std::invalid_argument("滤波器写法应为 ema:0.15 或 ma:5，收到: " + spec);
  }
  const std::string kind = spec.substr(0, colon);
  const double param = std::stod(spec.substr(colon + 1));

  if (kind == "ema") {
    if (param <= 0.0 || param > 1.0) throw std::invalid_argument("ema 的 alpha 要在 (0,1]");
    return std::make_unique<LowPass>(param);
  }
  if (kind == "ma") {
    if (param < 1.0) throw std::invalid_argument("ma 的窗口至少 1");
    return std::make_unique<MovingAverage>(static_cast<std::size_t>(param));
  }
  throw std::invalid_argument("不认识的滤波器: " + kind);
}

}  // namespace odomlab
