from setuptools import setup
setup(
    name='sweeper_bringup',
    version='0.1.0',
    packages=['sweeper_bringup'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/sweeper_bringup']),
                ('share/sweeper_bringup', ['package.xml'])],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='learner', maintainer_email='learner@example.com',
    description='Launch files for sweeper demo',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': []},
)
