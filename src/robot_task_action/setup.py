import os
from glob import glob
from setuptools import setup

package_name = 'robot_task_action'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Register launch files
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='chinmayagouda',
    maintainer_email='chinmaygoudapatil@gmail.com',
    description='Robot task action server and client using ROS2 Actions',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'action_server = robot_task_action.action_server:main',
            'action_client = robot_task_action.action_client:main',
        ],
    },
)
