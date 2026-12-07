from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'emg_force_py_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        
        # --- CRITICAL CONFIGURATION LINES ---
        # This grabs any launch file inside your launch directory and copies it to share/
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
        # This grabs all yaml config files inside your config directory dynamically
        (os.path.join('share', package_name, 'config'), glob(os.path.join('config', '*.yaml'))),
    ],
    
    install_requires=[
        'setuptools',
        'mindrove',
        'pyserial',  # Fixed naming to match standard serial tracking packages
        ],
    zip_safe=True,
    maintainer='abdullah',
    maintainer_email='104906954+AbdullahAlmansour@users.noreply.github.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            "emg_publisher = emg_force_py_pkg.emg_publisher:main",
            "force_publisher = emg_force_py_pkg.force_publisher:main",
            "mmg_publisher = emg_force_py_pkg.mmg_publisher:main",
            "gui_emg_plotter = emg_force_py_pkg.gui_emg_plotter:main",
            "gui_mmg_plotter = emg_force_py_pkg.gui_mmg_plotter:main",
            "gui_force_plotter = emg_force_py_pkg.gui_force_plotter:main",
            "gui_angle_tracking_plotter = emg_force_py_pkg.gui_angle_tracking_plotter:main"
        ],
    },
)