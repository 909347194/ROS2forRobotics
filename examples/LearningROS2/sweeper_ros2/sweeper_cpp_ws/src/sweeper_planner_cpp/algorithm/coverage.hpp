// Grid-based Boustrophedon coverage — C++ port of PythonRobotics GridBasedSweepCPP
#pragma once
#include <vector>
#include <cmath>
#include "bug.hpp"

namespace sweeper::algo {

class CoveragePlanner {
public:
    CoveragePlanner(double xmin, double xmax, double ymin, double ymax,
                    const std::vector<CircleObstacle>& obs, double res = 0.5, double rr = 0.2)
        : xmin_(xmin), xmax_(xmax), ymin_(ymin), ymax_(ymax), obs_(obs), res_(res), rr_(rr) {}

    std::pair<std::vector<double>, std::vector<double>> planning() {
        std::vector<double> rx, ry;
        int nx = static_cast<int>((xmax_-xmin_)/res_) + 1;
        int ny = static_cast<int>((ymax_-ymin_)/res_) + 1;
        bool l2r = true;
        for (int jy = 0; jy < ny; ++jy) {
            double y = ymin_ + jy*res_;
            for (int k = 0; k < nx; ++k) {
                int ix = l2r ? k : (nx-1-k);
                double x = xmin_ + ix*res_;
                if (!occupied(x, y)) { rx.push_back(x); ry.push_back(y); }
            }
            l2r = !l2r;
        }
        return {rx, ry};
    }
    double path_length(const std::vector<double>& xs, const std::vector<double>& ys) const {
        double len = 0.0;
        for (size_t i = 1; i < xs.size(); ++i) len += std::hypot(xs[i]-xs[i-1], ys[i]-ys[i-1]);
        return len;
    }
private:
    double xmin_, xmax_, ymin_, ymax_;
    std::vector<CircleObstacle> obs_;
    double res_, rr_;
    bool occupied(double x, double y) const {
        for (const auto& o : obs_) if (std::hypot(x-o.x, y-o.y) <= o.r + rr_) return true;
        return false;
    }
};
} // namespace sweeper::algo
