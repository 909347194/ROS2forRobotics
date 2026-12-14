#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""假激光发布器：把 P1 的 CSV 当成一台 10 Hz 雷达播出去。

    python3 fake_scan_pub.py ../p1_lab/data/scan_room.csv --rate 10 --loop 2
"""
import argparse
import csv
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan


class FakeScanPub(Node):
    def __init__(self, frames, rate):
        super().__init__("fake_scan_pub")
        self.pub = self.create_publisher(LaserScan, "scan", qos_profile_sensor_data)
        self.frames = frames
        self.timer = self.create_timer(1.0 / rate, self.tick)
        self.i = 0
        self.get_logger().info(f"fake_scan_pub 启动：{len(frames)} 帧 @ {rate} Hz")

    def tick(self):
        stamp = self.get_clock().now().to_msg()
        msg = LaserScan()
        msg.header.stamp = stamp
        msg.header.frame_id = "laser"
        msg.angle_min = -math.pi
        msg.angle_max = math.pi - math.radians(1.0)
        msg.angle_increment = math.radians(1.0)
        msg.range_min = 0.12
        msg.range_max = 8.0
        msg.ranges = self.frames[self.i % len(self.frames)]
        self.pub.publish(msg)
        self.i += 1


def load(path):
    frames = {}
    with open(path) as f:
        for row in csv.DictReader(f):
            idx = int(row["frame"])
            beam = int(row["beam"])
            val = float(row["range_m"])
            frames.setdefault(idx, []).append((beam, val))
    out = []
    for idx in sorted(frames):
        beams = [v for _, v in sorted(frames[idx])]
        out.append(beams)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--rate", type=float, default=10.0)
    ap.add_argument("--seconds", type=float, default=3.0)
    args = ap.parse_args()

    rclpy.init()
    node = FakeScanPub(load(args.csv), args.rate)
    end = node.get_clock().now().nanoseconds + int(args.seconds * 1e9)
    while rclpy.ok() and node.get_clock().now().nanoseconds < end:
        rclpy.spin_once(node, timeout_sec=0.1)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
