"""
Dynamic Window Approach local obstacle avoidance.
移植自 PythonRobotics/PathPlanning/DynamicWindowApproach/dynamic_window_approach.py
(Atsushi Sakai, Apache-2.0)。去掉 matplotlib，保留纯计算核心。
"""
import math
import numpy as np


class DWAConfig:
    def __init__(self, **kw):
        self.max_speed = kw.get('max_speed', 1.0)
        self.min_speed = kw.get('min_speed', -0.5)
        self.max_yaw_rate = kw.get('max_yaw_rate', 40.0 * math.pi / 180.0)
        self.max_accel = kw.get('max_accel', 0.2)
        self.max_delta_yaw_rate = kw.get('max_delta_yaw_rate', 40.0 * math.pi / 180.0)
        self.v_resolution = kw.get('v_resolution', 0.01)
        self.yaw_rate_resolution = kw.get('yaw_rate_resolution', 0.1 * math.pi / 180.0)
        self.dt = kw.get('dt', 0.1)
        self.predict_time = kw.get('predict_time', 3.0)
        self.to_goal_cost_gain = kw.get('to_goal_cost_gain', 0.15)
        self.speed_cost_gain = kw.get('speed_cost_gain', 1.0)
        self.obstacle_cost_gain = kw.get('obstacle_cost_gain', 1.0)
        self.robot_stuck_flag_cons = kw.get('robot_stuck_flag_cons', 0.001)
        self.robot_radius = kw.get('robot_radius', 0.5)


def motion(x, u, dt):
    """x=[x,y,yaw,v,w], u=[v,w]"""
    x[2] += u[1] * dt
    x[0] += u[0] * math.cos(x[2]) * dt
    x[1] += u[0] * math.sin(x[2]) * dt
    x[3], x[4] = u[0], u[1]
    return x


def calc_dynamic_window(x, config):
    vs = [config.min_speed, config.max_speed, -config.max_yaw_rate, config.max_yaw_rate]
    vd = [x[3] - config.max_accel * config.dt,
          x[3] + config.max_accel * config.dt,
          x[4] - config.max_delta_yaw_rate * config.dt,
          x[4] + config.max_delta_yaw_rate * config.dt]
    return [max(vs[0], vd[0]), min(vs[1], vd[1]),
            max(vs[2], vd[2]), min(vs[3], vd[3])]


def predict_trajectory(x_init, v, y, config):
    x = np.array(x_init, dtype=float)
    trajectory = np.array(x)
    time = 0.0
    while time <= config.predict_time:
        x = motion(x, [v, y], config.dt)
        trajectory = np.vstack((trajectory, x))
        time += config.dt
    return trajectory


def calc_control_and_trajectory(x, dw, config, goal, ob):
    x_init = x[:]
    min_cost = float('inf')
    best_u = [0.0, 0.0]
    best_trajectory = np.array([x])
    for v in np.arange(dw[0], dw[1], config.v_resolution):
        for y in np.arange(dw[2], dw[3], config.yaw_rate_resolution):
            trajectory = predict_trajectory(x_init, v, y, config)
            # 到目标代价
            to_goal_cost = config.to_goal_cost_gain * calc_to_goal_cost(trajectory, goal)
            # 速度代价（鼓励快）
            speed_cost = config.speed_cost_gain * (config.max_speed - trajectory[-1, 3])
            # 障碍代价
            ob_cost = config.obstacle_cost_gain * calc_obstacle_cost(trajectory, ob, config)
            final_cost = to_goal_cost + speed_cost + ob_cost
            if min_cost >= final_cost:
                min_cost = final_cost
                best_u = [v, y]
                best_trajectory = trajectory
                # 防卡住：目标很近但速度几乎为0时强制前进
                if abs(best_u[0]) < config.robot_stuck_flag_cons and \
                        math.hypot(x[0] - goal[0], x[1] - goal[1]) < config.robot_radius:
                    best_u[0] = -config.robot_stuck_flag_cons
    return best_u, best_trajectory


def calc_obstacle_cost(trajectory, ob, config):
    if len(ob) == 0:
        return 0.0
    min_r = float('inf')
    for i in range(len(trajectory)):
        for iob in range(len(ob)):
            dx = trajectory[i, 0] - ob[iob, 0]
            dy = trajectory[i, 1] - ob[iob, 1]
            r = math.hypot(dx, dy)
            if r <= config.robot_radius:
                return float('inf')
            min_r = min(min_r, r)
    return 1.0 / min_r


def calc_to_goal_cost(trajectory, goal):
    dx = goal[0] - trajectory[-1, 0]
    dy = goal[1] - trajectory[-1, 1]
    return math.atan2(dy, dx) - trajectory[-1, 2]


def dwa_control(x, config, goal, ob):
    """返回 (u, trajectory)，u=[v, w]"""
    dw = calc_dynamic_window(x, config)
    return calc_control_and_trajectory(x, dw, config, goal, ob)
