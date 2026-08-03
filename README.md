# 第13组 机器人作业

WPR机器人 SLAM建图、自主导航、物品抓取

- ROS 版本：ROS Noetic
- 仿真平台：Gazebo
- 组号：第13组
- GitHub：https://github.com/QIAO136/robot_course_group_13

## 软件包
- wpr_simulation：仿真环境与 launch 文件
- wpb_home：机械臂抓取行为节点
- waterplus_map_tools：地图工具

## 快速运行
roslaunch wpr_simulation wpb_gmapping.launch
roslaunch wpr_simulation wpb_navigation.launch
roslaunch wpr_simulation wpb_table.launch
rosrun wpb_home_tutorials wpb_home_grab_client
