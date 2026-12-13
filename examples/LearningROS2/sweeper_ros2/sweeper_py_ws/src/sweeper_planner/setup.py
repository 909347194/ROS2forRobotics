from setuptools import setup, find_packages

setup(
    name='sweeper_planner',
    version='0.1.0',
    packages=find_packages(),
    install_requires=['numpy'],
    entry_points={
        'console_scripts': [
            'planner_node = sweeper_planner.planner_node:main',
            'algorithm_demo = sweeper_planner.algorithm_demo:main',
            'coverage_bridge = sweeper_planner.coverage_bridge:main',
        ],
    },
)
