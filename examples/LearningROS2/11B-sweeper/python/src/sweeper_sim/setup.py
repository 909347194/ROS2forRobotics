from setuptools import setup
import os
from glob import glob
pkg = 'sweeper_sim'
setup(
    name=pkg, version='1.0.0', packages=[pkg],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + pkg]),
        ('share/' + pkg, ['package.xml']),
        (os.path.join('share', pkg, 'worlds'), glob('worlds/*.sdf')),
        (os.path.join('share', pkg, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'], zip_safe=True,
    maintainer='ROS2 Course', maintainer_email='dev@example.com',
    description='Gazebo simulation world and ROS-Gz bridge',
    license='Apache-2.0', entry_points={'console_scripts': []},
)
