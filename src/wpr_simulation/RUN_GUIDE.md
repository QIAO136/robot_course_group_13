# WPR SLAM + Grasp Demo 运行指南

## 快速开始 (3步)

### 步骤 1: 编译工作空间
```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

### 步骤 2: 清理环境
```bash
killall -9 roslaunch rosrun gazebo gzserver gzclient rviz python3
```

### 步骤 3: 启动Demo
```bash
roslaunch wpr_simulation wpb_slam_grab.launch
```

**等待30-60秒**,直到看到:
- Gazebo窗口打开
- RViz窗口打开
- 终端显示 "WPR Robot Keyboard Control" 菜单

---

## 键盘控制方法

按照开源项目标准做法,键盘控制是**独立程序**,不在launch中启动:

**终端1 - 启动Demo:**
```bash
roslaunch wpr_simulation wpb_slam_grab.launch
```

**终端2 - 运行键盘控制 (单独启动):**
```bash
rosrun wpr_simulation remote_keyboard_ctrl.py
```

**控制键位:**
- **W** - 前进
- **S** - 后退
- **A** - 左转
- **D** - 右转
- **Q** - 加速
- **Z** - 减速
- **空格** - 停止/暂停
- **CTRL+C** - 退出程序

**说明:**
- 键盘控制作为独立ROS节点运行
- 可以随时启动/停止
- 不会因为launch终端关闭而停止
- 符合ROS开源项目标准做法

---

## 测试SLAM建图

### 基本移动
- **W** - 前进
- **S** - 后退
- **A** - 左转
- **D** - 右转
- **空格** - 停止

### 组合移动
- **Q** - 前进+左转
- **E** - 前进+右转
- **Z** - 后退+左转
- **C** - 后退+右转

### 速度调节
- **1** - 慢速
- **2** - 中速 (默认)
- **3** - 快速

---

## 测试SLAM建图

### 1. 探索环境
- 使用WASD键控制机器人
- 绕房间一周,扫描所有墙壁和家具
- 建议路径: 从起点(-6, -0.5)开始,顺时针绕行

### 2. 观察地图构建
在RViz中查看:
- 白色区域 = 已知空间
- 黑色区域 = 障碍物
- 红色点 = 激光雷达数据

### 3. 保存地图
打开新终端:
```bash
rosrun map_server map_saver -f ~/catkin_ws/src/wpr_simulation/maps/my_map
```

---

## 测试抓取功能

### 方法1: 使用客户端 (推荐)
```bash
# 打开新终端
rosrun wpb_home_tutorials wpb_home_grab_client

# 按提示输入:
# 1 = 抓取红色瓶子
# 2 = 抓取绿色瓶子
```

### 方法2: 手动发送命令
```bash
# 1. 将机器人开到桌子附近 (x≈1.2, y≈0)

# 2. 发送抓取目标位置
rostopic pub /wpb_home/grab_action geometry_msgs/Pose \
  "{position: {x: 1.0, y: 0.0, z: 0.8}}" --once

# 3. 触发抓取
rostopic pub /wpb_home/behaviors std_msgs/String "grab start" --once

# 4. 查看结果
rostopic echo /wpb_home/grab_result
```

---

## 完整测试流程

### 阶段1: 基础测试 (5分钟)
```bash
# 1. 启动demo
roslaunch wpr_simulation wpb_slam_grab.launch

# 2. 测试键盘控制
# 按 W/S/A/D 测试移动

# 3. 测试停止
# 按空格键
```

### 阶段2: SLAM建图 (10分钟)
```bash
# 1. 控制机器人探索环境
# 2. 在RViz中观察地图构建
# 3. 保存地图
rosrun map_server map_saver -f ~/catkin_ws/src/wpr_simulation/maps/my_map
```

### 阶段3: 物体抓取 (5分钟)
```bash
# 1. 将机器人开到桌子旁
# 2. 运行抓取客户端
rosrun wpb_home_tutorials wpb_home_grab_client

# 3. 选择抓取目标
# 4. 观察机械臂运动
```

---

## 常用命令

### 查看话题
```bash
# 查看所有话题
rostopic list

# 查看速度命令
rostopic echo /cmd_vel

# 查看激光数据
rostopic echo /scan

# 查看检测到的物体
rostopic echo /wpb_home_objects_3d/objects

# 查看机械臂状态
rostopic echo /wpb_home/joint_states
```

### 查看节点
```bash
# 查看所有节点
rosnode list

# 查看节点信息
rosnode info /slam_gmapping
rosnode info /wpb_home_grab_action
```

### 手动控制
```bash
# 前进
rostopic pub /cmd_vel geometry_msgs/Twist \
  "{linear: {x: 0.3, y: 0, z: 0}, angular: {x: 0, y: 0, z: 0}}" -r 10

# 停止
rostopic pub /cmd_vel geometry_msgs/Twist \
  "{linear: {x: 0, y: 0, z: 0}, angular: {x: 0, y: 0, z: 0}}"
```

---

## 故障排除

### 问题1: 机器人模型加载失败
**症状:** `Spawn service timed out`

**解决:**
- 等待更长时间 (1-2分钟)
- 重启demo
- 检查Gazebo是否正常运行

### 问题2: 键盘无响应
**症状:** 按键后机器人不移动

**解决:**
- 确保焦点在launch终端
- 检查是否正确按键
- 查看 `/cmd_vel` 话题:
  ```bash
  rostopic echo /cmd_vel
  ```

### 问题3: 机械臂不动
**症状:** 抓取命令发出后无反应

**解决:**
```bash
# 检查控制器
rostopic list | grep position

# 检查物体检测
rostopic echo /wpb_home/objects_3d/objects

# 手动测试机械臂
rostopic pub /wpb_home/elbow_forearm_position_controller/command std_msgs/Float64 "{data: 0.5}"
```

### 问题4: 性能卡顿
**解决:**
- 关闭RViz中不必要的显示
- 降低Gazebo渲染质量
- 重启demo

---

## 清理环境

测试完成后,清理所有进程:
```bash
killall -9 roslaunch rosrun gazebo gzserver gzclient rviz python3
```

---

## 文件说明

| 文件 | 说明 |
|------|------|
| `wpb_slam_grab.launch` | 主启动文件 (SLAM + 抓取) |
| `remote_keyboard_ctrl.py` | 键盘控制程序 (独立运行,符合ROS开源标准) |
| `TESTING_GUIDE.md` | 详细测试指南 |
| `RUN_GUIDE.md` | 本文件,快速运行指南 |
| `PLANE_DETECTION_FIX.md` | 平面检测问题解决方案 |

---

## 下一步

1. ✅ 完成基础测试
2. ✅ 保存地图
3. ✅ 测试抓取
4. 🎯 尝试导航:
   ```bash
   roslaunch wpr_simulation wpb_navigation.launch
   ```
5. 🎯 开发自定义行为

祝使用愉快!