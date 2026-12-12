from setuptools import setup
import os
from glob import glob
pkg = 'sweeper_description'
setup(
    name=pkg,
    version='1.0.0',
    packages=[pkg],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + pkg]),
        ('share/' + pkg, ['package.xml']),
        (os.path.join('share', pkg, 'urdf'), glob('urdf/*.xacro')),
        (os.path.join('share', pkg, 'config'), glob('config/*.yaml')),
        (os.path.join('share', pkg, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ROS2 Course',
    maintainer_email='dev@example.com',
    description='URDF description of the sweeper robot',
    license='Apache-2.0',
    entry_points={'console_scripts': []},
)
