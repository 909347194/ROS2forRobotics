from setuptools import setup
setup(
    name='sweeper_sim',
    version='0.1.0',
    packages=['sweeper_sim'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/sweeper_sim']),
                ('share/sweeper_sim', ['package.xml'])],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='learner', maintainer_email='learner@example.com',
    description='Gazebo worlds for sweeper',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': []},
)
