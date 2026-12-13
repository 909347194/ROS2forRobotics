// A* grid path planning — C++ port of PythonRobotics/PathPlanning/AStar/a_star.py
#pragma once
#include <vector>
#include <cmath>
#include <queue>
#include <tuple>
#include <limits>
#include <algorithm>

namespace sweeper::algo {

struct Node {
    int x, y;
    double cost;
    int parent;
    Node(int x_, int y_, double c, int p) : x(x_), y(y_), cost(c), parent(p) {}
};

class AStarPlanner {
public:
    AStarPlanner(const std::vector<double>& ox, const std::vector<double>& oy,
                 double resolution, double rr)
        : res_(resolution), rr_(rr) {
        min_x_ = *std::min_element(ox.begin(), ox.end());
        min_y_ = *std::min_element(oy.begin(), oy.end());
        max_x_ = *std::max_element(ox.begin(), ox.end());
        max_y_ = *std::max_element(oy.begin(), oy.end());
        xw_ = static_cast<int>(std::round((max_x_ - min_x_) / res_));
        yw_ = static_cast<int>(std::round((max_y_ - min_y_) / res_));
        map_.assign(xw_ * yw_, false);
        for (int ix = 0; ix < xw_; ++ix) {
            for (int iy = 0; iy < yw_; ++iy) {
                double x = ix * res_ + min_x_, y = iy * res_ + min_y_;
                for (size_t k = 0; k < ox.size(); ++k)
                    if (std::hypot(ox[k] - x, oy[k] - y) <= rr_) { map_[ix*yw_+iy] = true; break; }
            }
        }
    }

    std::pair<std::vector<double>, std::vector<double>> planning(
            double sx, double sy, double gx, double gy) {
        int si = xy(sx, min_x_), sj = xy(sy, min_y_);
        int gi = xy(gx, min_x_), gj = xy(gy, min_y_);
        Node start(si, sj, 0.0, -1), goal(gi, gj, 0.0, -1);
        std::vector<Node> open{start};
        std::vector<bool> closed(xw_ * yw_, false);
        std::vector<int> parent(xw_ * yw_, -1);
        std::vector<double> gscore(xw_ * yw_, std::numeric_limits<double>::infinity());
        gscore[idx(start)] = 0.0;
        const int dx[4] = {1, 0, -1, 0};
        const int dy[4] = {0, 1, 0, -1};
        while (!open.empty()) {
            // 取 f 最小
            size_t bi = 0; double bf = this->f(open[0], goal);
            for (size_t i = 1; i < open.size(); ++i) { double fv = this->f(open[i], goal); if (fv < bf) { bf = fv; bi = i; } }
            Node cur = open[bi]; open.erase(open.begin() + static_cast<long>(bi));
            int cid = idx(cur);
            if (closed[cid]) continue;
            closed[cid] = true;
            if (cur.x == goal.x && cur.y == goal.y) { goal.cost = cur.cost; parent[cid] = cur.parent; break; }
            for (int d = 0; d < 4; ++d) {
                Node nb(cur.x + dx[d], cur.y + dy[d], cur.cost + 1.0, cid);
                if (!valid(nb)) continue;
                int nid = idx(nb);
                if (closed[nid]) continue;
                double ng = cur.cost + 1.0;
                if (ng < gscore[nid]) { gscore[nid] = ng; parent[nid] = cid; open.push_back(nb); }
            }
        }
        // 回溯（从 goal 索引开始）
        std::vector<double> rx, ry;
        int gid = gi * yw_ + gj;
        if (gid >= 0 && gid < static_cast<int>(parent.size()) && parent[gid] != -1) {
            int cur = gid;
            while (cur != -1) {
                int ix = cur / yw_, iy = cur % yw_;
                rx.push_back(ix * res_ + min_x_); ry.push_back(iy * res_ + min_y_);
                cur = parent[cur];
            }
            std::reverse(rx.begin(), rx.end());
            std::reverse(ry.begin(), ry.end());
        }
        return {rx, ry};
    }
private:
    double res_, rr_, min_x_, min_y_, max_x_, max_y_;
    int xw_, yw_;
    std::vector<bool> map_;
    int xy(double p, double minp) const { return static_cast<int>(std::round((p - minp) / res_)); }
    int idx(const Node& n) const { return n.y * xw_ + n.x; }
    bool valid(const Node& n) const {
        if (n.x < 0 || n.x >= xw_ || n.y < 0 || n.y >= yw_) return false;
        return !map_[n.x * yw_ + n.y];
    }
    double f(const Node& n, const Node& g) const { return n.cost + std::hypot(n.x - g.x, n.y - g.y); }
};
} // namespace sweeper::algo
