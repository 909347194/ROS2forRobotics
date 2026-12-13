from setuptools import setup
setup(
    name='sweeper_description',
    version='0.1.0',
    packages=['sweeper_description'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/sweeper_description']),
                ('share/sweeper_description', ['package.xml'])],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='learner', maintainer_email='learner@example.com',
    description='URDF model for sweeper robot',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': []},
)
