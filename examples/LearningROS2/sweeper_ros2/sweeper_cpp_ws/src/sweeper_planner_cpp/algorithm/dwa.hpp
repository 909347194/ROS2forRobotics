// Dynamic Window Approach — C++ port of PythonRobotics DWA
#pragma once
#include <vector>
#include <array>
#include <cmath>
#include <limits>
#include <algorithm>

namespace sweeper::algo {

struct DWAConfig {
    double max_speed = 1.0, min_speed = -0.5;
    double max_yaw_rate = 40.0 * M_PI / 180.0;
    double max_accel = 0.2, max_delta_yaw_rate = 40.0 * M_PI / 180.0;
    double v_resolution = 0.01, yaw_rate_resolution = 0.1 * M_PI / 180.0;
    double dt = 0.1, predict_time = 3.0;
    double to_goal_cost_gain = 0.15, speed_cost_gain = 1.0, obstacle_cost_gain = 1.0;
    double robot_radius = 0.5, robot_stuck_flag_cons = 0.001;
};

using State = std::array<double, 5>;   // x, y, yaw, v, w
using Control = std::array<double, 2>; // v, w
using Trajectory = std::vector<State>;

inline State motion(const State& x, const Control& u, double dt) {
    State r = x;
    r[2] += u[1] * dt;
    r[0] += u[0] * std::cos(r[2]) * dt;
    r[1] += u[0] * std::sin(r[2]) * dt;
    r[3] = u[0]; r[4] = u[1];
    return r;
}

inline std::array<double, 4> dynamic_window(const State& x, const DWAConfig& c) {
    return {std::max(c.min_speed, x[3] - c.max_accel * c.dt),
            std::min(c.max_speed, x[3] + c.max_accel * c.dt),
            std::max(-c.max_yaw_rate, x[4] - c.max_delta_yaw_rate * c.dt),
            std::min(c.max_yaw_rate, x[4] + c.max_delta_yaw_rate * c.dt)};
}

inline Trajectory predict_trajectory(const State& x0, double v, double w, const DWAConfig& c) {
    Trajectory tr{x0};
    State x = x0;
    for (double t = 0.0; t <= c.predict_time; t += c.dt)
        x = motion(x, {v, w}, c.dt), tr.push_back(x);
    return tr;
}

inline double obstacle_cost(const Trajectory& tr,
                            const std::vector<std::array<double,2>>& ob,
                            const DWAConfig& c) {
    if (ob.empty()) return 0.0;
    double min_r = std::numeric_limits<double>::infinity();
    for (const auto& p : tr) for (const auto& o : ob) {
        double r = std::hypot(p[0]-o[0], p[1]-o[1]);
        if (r <= c.robot_radius) return std::numeric_limits<double>::infinity();
        min_r = std::min(min_r, r);
    }
    return 1.0 / min_r;
}

inline double goal_cost(const Trajectory& tr, const std::array<double,2>& goal) {
    double dx = goal[0] - tr.back()[0], dy = goal[1] - tr.back()[1];
    return std::atan2(dy, dx) - tr.back()[2];
}

inline std::pair<Control, Trajectory> dwa_control(
        const State& x, const DWAConfig& c,
        const std::array<double,2>& goal,
        const std::vector<std::array<double,2>>& ob) {
    auto dw = dynamic_window(x, c);
    double min_cost = std::numeric_limits<double>::infinity();
    Control best{0.0, 0.0};
    Trajectory best_tr{x};
    for (double v = dw[0]; v < dw[1]; v += c.v_resolution)
        for (double w = dw[2]; w < dw[3]; w += c.yaw_rate_resolution) {
            auto tr = predict_trajectory(x, v, w, c);
            double cost = c.to_goal_cost_gain * goal_cost(tr, goal)
                        + c.speed_cost_gain * (c.max_speed - tr.back()[3])
                        + c.obstacle_cost_gain * obstacle_cost(tr, ob, c);
            if (cost <= min_cost) { min_cost = cost; best = {v, w}; best_tr = tr; }
        }
    return {best, best_tr};
}
} // namespace sweeper::algo
