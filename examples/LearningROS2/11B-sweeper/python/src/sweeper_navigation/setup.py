from setuptools import setup
import os
from glob import glob
pkg = 'sweeper_navigation'
setup(
    name=pkg, version='1.0.0',
    packages=[pkg],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + pkg]),
        ('share/' + pkg, ['package.xml']),
        (os.path.join('share', pkg, 'params'), glob('params/*.yaml')),
        (os.path.join('share', pkg, 'behavior_trees'), glob('behavior_trees/*.xml')),
        (os.path.join('share', pkg, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'], zip_safe=True,
    maintainer='ROS2 Course', maintainer_email='dev@example.com',
    description='Nav2 config and Python navigation nodes for the sweeper',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'cleaning_controller = sweeper_navigation.cleaning_controller:main',
        'robot_status_node = sweeper_navigation.robot_status_node:main',
        'dwa_monitor = sweeper_navigation.dwa_monitor:main',
    ]},
)
