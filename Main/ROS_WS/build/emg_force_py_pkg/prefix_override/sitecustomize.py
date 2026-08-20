import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/abdullah/Desktop/Implementation/ROS_WS/install/emg_force_py_pkg'
