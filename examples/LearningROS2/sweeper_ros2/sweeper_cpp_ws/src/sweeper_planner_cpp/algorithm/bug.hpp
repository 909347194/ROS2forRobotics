// Bug2 algorithm — C++ port of PythonRobotics BugPlanning
#pragma once
#include <vector>
#include <array>
#include <cmath>
#include <algorithm>

namespace sweeper::algo {

struct CircleObstacle { double x, y, r; };

class BugPlanner {
public:
    BugPlanner(std::array<double,2> start, std::array<double,2> goal,
               std::vector<CircleObstacle> obs, double step = 0.5, double rr = 0.3)
        : start_(start), goal_(goal), obs_(std::move(obs)), step_(step), rr_(rr) {}

    std::pair<std::vector<double>, std::vector<double>> planning(int max_iter = 3000) {
        std::vector<double> rx{start_[0]}, ry{start_[1]};
        auto p = start_;
        auto hit = start_;
        double closest = dist_goal(p);
        bool wall = false;
        int wdir = 1;
        for (int it = 0; it < max_iter; ++it) {
            if (dist_goal(p) <= step_) { rx.push_back(goal_[0]); ry.push_back(goal_[1]); break; }
            if (!wall) {
                double dx = goal_[0]-p[0], dy = goal_[1]-p[1];
                double d = std::hypot(dx, dy);
                std::array<double,2> cand{p[0]+dx/d*step_, p[1]+dy/d*step_};
                if (free_(cand)) { p = cand; rx.push_back(p[0]); ry.push_back(p[1]); closest = std::min(closest, dist_goal(p)); }
                else { hit = p; wall = true; }
            } else {
                const CircleObstacle* near = nullptr; double nd = 1e9;
                for (const auto& o : obs_) { double d = std::hypot(p[0]-o.x, p[1]-o.y); if (d < nd) { nd = d; near = &o; } }
                if (!near) { wall = false; continue; }
                double ang = std::atan2(p[1]-near->y, p[0]-near->x);
                double tang = ang + wdir * M_PI/2;
                std::array<double,2> cand{p[0]+std::cos(tang)*step_, p[1]+std::sin(tang)*step_};
                if (!free_(cand)) { wdir *= -1; tang = ang + wdir*M_PI/2; cand = {p[0]+std::cos(tang)*step_, p[1]+std::sin(tang)*step_}; }
                if (free_(cand)) { p = cand; rx.push_back(p[0]); ry.push_back(p[1]); }
                if (on_mline(p) && dist_goal(p) < closest - rr_) { wall = false; closest = dist_goal(p); }
            }
        }
        return {rx, ry};
    }
private:
    std::array<double,2> start_, goal_;
    std::vector<CircleObstacle> obs_;
    double step_, rr_;
    bool free_(const std::array<double,2>& p) const {
        for (const auto& o : obs_) if (std::hypot(p[0]-o.x, p[1]-o.y) <= o.r + rr_) return false;
        return true;
    }
    double dist_goal(const std::array<double,2>& p) const { return std::hypot(p[0]-goal_[0], p[1]-goal_[1]); }
    bool on_mline(const std::array<double,2>& p) const {
        double dx = goal_[0]-start_[0], dy = goal_[1]-start_[1];
        double seg2 = dx*dx + dy*dy;
        if (seg2 == 0) return std::hypot(p[0]-start_[0], p[1]-start_[1]) < 0.6;
        double t = std::clamp(((p[0]-start_[0])*dx + (p[1]-start_[1])*dy)/seg2, 0.0, 1.0);
        return std::hypot(p[0]-(start_[0]+t*dx), p[1]-(start_[1]+t*dy)) <= 0.6;
    }
};
} // namespace sweeper::algo
