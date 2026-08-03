# WPR SLAM + Grasp Demo 测试指南

## 测试前准备

### 1. 确保工作空间已编译
```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

### 2. 确保没有其他ROS进程在运行
```bash
killall -9 roslaunch rosrun gazebo gzserver gzclient rviz python3
```

---

## 完整测试步骤

### 步骤 1: 启动Demo
```bash
roslaunch wpr_simulation wpb_slam_grab.launch
```

**预期结果:**
- Gazebo窗口打开,显示RoboCup@Home环境
- RViz窗口打开,显示机器人模型
- 终端显示键盘控制说明

**等待时间:** 约30-60秒让所有节点启动

---

### 步骤 2: 测试键盘控制

键盘控制是独立程序,需要单独启动:

**打开新终端,运行:**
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
- **CTRL+C** - 退出

**预期结果:** 
- 终端显示 "Reading from keyboard"
- 按W键机器人前进
- Gazebo中机器人相应移动
- RViz中机器人模型同步移动

---

### 步骤 3: 测试SLAM建图

#### 3.1 使用键盘控制探索环境
- 用WASD键控制机器人在环境中移动
- 探索房间、走廊、家具周围
- 建议路径: 从起点(-6, -0.5)开始,绕房间一周

#### 3.2 观察建图过程
在RViz中观察:
- **地图更新**: 白色区域表示已知空间
- **激光扫描**: 红色点云显示激光雷达数据
- **机器人位姿**: 绿色箭头显示机器人位置和方向

**预期结果:**
- 地图逐渐构建完成
- 墙壁和家具在地图上显示为黑色障碍物
- 机器人轨迹可见

---

### 步骤 4: 保存地图

建图完成后,打开新终端:
```bash
# 保存地图
rosrun map_server map_saver -f ~/catkin_ws/src/wpr_simulation/maps/my_slam_map
```

**预期结果:**
- 生成 `my_slam_map.pgm` (地图图像)
- 生成 `my_slam_map.yaml` (地图元数据)

---

### 步骤 5: 测试3D物体检测

#### 5.1 将机器人开到桌子附近
- 用键盘控制机器人移动到桌子旁边 (位置约 x=1.2, y=0)
- 确保Kinect2相机能看见桌子上的瓶子

#### 5.2 观察物体检测
```bash
# 查看检测到的物体
rostopic echo /wpb_home_objects_3d/objects
```

**预期结果:**
- 终端显示检测到的物体信息
- 包括桌子和瓶子的位置坐标

---

### 步骤 6: 测试抓取功能

#### 6.1 启动抓取客户端
打开新终端:
```bash
rosrun wpb_home_tutorials wpb_home_grab_client
```

#### 6.2 执行抓取
客户端会提示输入抓取目标:
```
Input grab object:
```

输入 `1` 抓取红色瓶子,或 `2` 抓取绿色瓶子

**预期结果:**
- 机械臂开始运动
- 机械臂移动到桌子上方
- 夹爪闭合抓取瓶子
- 机械臂抬起瓶子

---

### 步骤 7: 测试导航功能 (可选)

如果已保存地图,可以测试导航:

#### 7.1 启动导航
```bash
roslaunch wpr_simulation wpb_navigation.launch
```

#### 7.2 发送导航目标
```bash
rosrun wpb_home_tutorials demo_simple_goal.py
```

或在RViz中使用2D Nav Goal工具点击目标位置

---

## 常见问题和解决方案

### 问题 1: 机器人模型加载失败
**症状:** 
```
Spawn service timed out waiting for entity to appear
```

**解决方案:**
- 等待更长时间 (可能需1-2分钟)
- 重启demo
- 检查Gazebo是否正常运行

### 问题 2: 键盘控制无响应
**症状:** 按键后机器人不移动

**解决方案:**
- 确保焦点在运行launch的终端窗口
- 检查是否按下了正确的键
- 查看终端是否有错误信息
- 确认 `cmd_vel` 话题正在发布:
  ```bash
  rostopic echo /cmd_vel
  ```

### 问题 3: SLAM建图效果差
**症状:** 地图不完整或有很多噪声

**解决方案:**
- 降低移动速度
- 更缓慢地探索环境
- 确保激光雷达数据正常:
  ```bash
  rostopic echo /scan
  ```

### 问题 4: 机械臂不响应
**症状:** 抓取命令发出后机械臂不动

**解决方案:**
- 确认机械臂控制器已加载:
  ```bash
  rostopic list | grep position
  ```
- 检查是否检测到物体:
  ```bash
  rostopic echo /wpb_home_objects_3d/objects
  ```
- 手动测试机械臂关节:
  ```bash
  rostopic pub /wpb_home/elbow_forearm_position_controller/command std_msgs/Float64 "data: 0.5"
  ```

### 问题 5: 性能问题 (卡顿)
**症状:** 仿真运行缓慢,响应延迟

**解决方案:**
- 关闭不必要的RViz显示
- 降低Gazebo渲染质量
- 禁用一些视觉传感器:
  ```bash
  roslaunch wpr_simulation wpb_slam_grab.launch use_keyboard:=true
  ```

---

## 性能优化建议

### 低配置电脑推荐设置

修改 `wpb_slam_grab.launch`,注释掉以下部分:
```xml
<!-- 降低更新频率 -->
<node pkg="gmapping" type="slam_gmapping" name="slam_gmapping">
  <param name="maxUrange" value="3.0"/>
  <param name="maxRange" value="6.0"/>
</node>

<!-- 禁用Kinect RGB相机 (保留深度相机) -->
<!-- <gazebo reference="kinect2_rgb_optical_frame"> ... </gazebo> -->
```

---

## 测试检查清单

使用此清单跟踪测试进度:

### 基础功能
- [ ] Demo成功启动
- [ ] Gazebo正常显示
- [ ] RViz正常显示
- [ ] 键盘控制响应
- [ ] 机器人能移动

### SLAM功能
- [ ] 激光雷达数据正常
- [ ] 地图开始构建
- [ ] 地图质量良好
- [ ] 地图保存成功

### 视觉和抓取
- [ ] Kinect2深度相机工作
- [ ] 3D物体检测正常
- [ ] 检测到桌子和瓶子
- [ ] 机械臂控制器加载
- [ ] 抓取命令执行
- [ ] 机械臂运动正常

### 集成测试
- [ ] 能在建图同时使用键盘控制
- [ ] 能在探索时检测物体
- [ ] 能执行抓取动作
- [ ] 系统稳定运行5分钟以上

---

## 快速测试命令参考

```bash
# 查看所有话题
rostopic list

# 查看机器人速度
rostopic echo /cmd_vel

# 查看激光数据
rostopic echo /scan

# 查看检测到的物体
rostopic echo /wpb_home_objects_3d/objects

# 查看机械臂关节状态
rostopic echo /wpb_home/joint_states

# 查看当前地图
rosrun map_server map_saver -f /tmp/test_map

# 查看TF树
rosrun tf view_frames

# 查看节点信息
rosnode list
rosnode info /slam_gmapping
```

---

## 下一步

测试完成后,你可以:
1. 优化地图质量
2. 测试更复杂的抓取场景
3. 集成导航功能
4. 开发自定义行为
5. 添加更多物体到环境

祝测试顺利!