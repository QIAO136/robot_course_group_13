# 平面检测问题解决方案

## 问题描述

运行demo时看到以下警告/错误:
```
[WARN] Could not estimate a planar model for the given dataset.
Could not find a plane in the scene.
[pcl::RandomSampleConsensus::computeModel] RANSAC found no model.
[pcl::SACSegmentation::segment] Error segmenting the model! No solution found.
[INFO] Planes: 0
```

## 问题原因

`wpb_home_objects_3d` 节点使用Kinect2点云数据检测桌面平面,当:

1. **机器人位置不当** - Kinect2相机看不到桌子
2. **点云数据不足** - 没有足够的点来拟合平面
3. **距离太远** - 桌子超出Kinect2检测范围
4. **角度不对** - 相机没有正对桌面
5. **环境太暗** - 点云质量差

## 解决方案

### 方案1: 调整机器人位置 (最简单)

**将机器人开到桌子附近:**

```bash
# 方法A: 使用键盘控制
roslaunch wpr_simulation wpb_slam_grab.launch
# 按 W/S/A/D 移动机器人到桌子旁边
# 目标位置: x≈1.2, y≈0, 面向桌子

# 方法B: 使用远程控制
rosrun wpr_simulation remote_keyboard_ctrl.py
```

**正确位置:**
- 距离桌子约1-2米
- Kinect2相机正对桌面
- 桌子在相机视野内

---

### 方案2: 手动发送机器人到目标位置

```bash
# 1. 启动demo
roslaunch wpr_simulation wpb_slam_grab.launch &

# 2. 发送导航目标到桌子旁边
rostopic pub /move_base_simple/goal geometry_msgs/PoseStamped \
  "{header: {frame_id: map}, pose: {position: {x: 1.2, y: 0.0, z: 0.0}, orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}}}" --once

# 3. 等待机器人到达 (约10-20秒)
```

---

### 方案3: 调整平面检测参数

编辑配置文件 `wpb_home_bringup/config/wpb_home.yaml`:

```yaml
# 平面检测参数
plane_detection:
  # 降低平面拟合的阈值 (更宽松)
  distance_threshold: 0.02  # 默认0.01, 增加到0.02-0.03
  
  # 增加最大迭代次数
  max_iterations: 1000  # 默认100, 增加到1000
  
  # 设置平面法向量约束 (桌面通常是水平的)
  normal_x: 0.0
  normal_y: 0.0
  normal_z: 1.0  # 朝上
  normal_distance_weight: 0.1
  
  # 点云过滤参数
  min_points: 100  # 最少需要的点数
  voxel_size: 0.01  # 体素滤波大小
```

---

### 方案4: 检查点云数据

```bash
# 1. 查看Kinect2点云话题
rostopic list | grep points

# 2. 查看点云数据
rostopic echo /kinect2/sd/points -n 1

# 3. 在RViz中可视化点云
# 添加 PointCloud2 显示
# 话题: /kinect2/sd/points
```

**如果看不到点云:**
- 检查Kinect2传感器是否正常
- 检查Gazebo中Kinect2是否在运行
- 重启demo

---

### 方案5: 使用调试模式

创建调试脚本 `debug_plane_detection.py`:

```python
#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import PointCloud2
from sensor_msgs import point_cloud2

def callback(data):
    print(f"Received point cloud with {data.width}x{data.height} points")
    
    # 转换并打印前10个点
    points = list(point_cloud2.read_points(data, skip_nans=True, field_names=("x", "y", "z")))
    print("First 10 points:")
    for i, point in enumerate(points[:10]):
        print(f"  {i}: x={point[0]:.3f}, y={point[1]:.3f}, z={point[2]:.3f}")
    
    # 统计z轴范围
    z_values = [p[2] for p in points]
    if z_values:
        print(f"Z range: {min(z_values):.3f} to {max(z_values):.3f}")
        print(f"Mean Z: {sum(z_values)/len(z_values):.3f}")

rospy.init_node('debug_plane_detection')
rospy.Subscriber('/kinect2/sd/points', PointCloud2, callback)
rospy.spin()
```

运行:
```bash
rosrun wpr_simulation debug_plane_detection.py
```

---

### 方案6: 临时禁用平面检测

如果只是测试抓取,可以手动发送抓取命令:

```bash
# 1. 将机器人开到桌子旁边
# 2. 直接发送抓取目标 (假设已知位置)
rostopic pub /wpb_home/grab_action geometry_msgs/Pose \
  "{position: {x: 1.0, y: 0.0, z: 0.8}}" --once

# 3. 触发抓取
rostopic pub /wpb_home/behaviors std_msgs/String "grab start" --once
```

---

## 推荐的测试步骤

### 步骤1: 启动demo
```bash
roslaunch wpr_simulation wpb_slam_grab.launch
```

### 步骤2: 检查点云
```bash
# 新终端
rostopic echo /kinect2/sd/points -n 1
# 应该看到点云数据
```

### 步骤3: 调整机器人位置
- 使用键盘控制机器人
- 移动到桌子旁边 (x≈1.2, y≈0)
- 确保Kinect2能看见桌面

### 步骤4: 观察平面检测
```bash
# 新终端
rostopic echo /wpb_home/objects_3d/objects
# 应该看到检测到的平面信息
```

### 步骤5: 测试抓取
```bash
rosrun wpb_home_tutorials wpb_home_grab_client
```

---

## 常见错误和解决

### 错误1: "Planes: 0" 持续出现
**原因:** 机器人位置不对或点云质量差

**解决:**
1. 将机器人移到桌子旁边
2. 确保Kinect2正对桌面
3. 距离桌子1-2米

### 错误2: 点云数据为空
**原因:** Kinect2传感器未正常工作

**解决:**
```bash
# 检查Kinect2话题
rostopic list | grep kinect2

# 应该看到:
# /kinect2/hd/image_color_rect
# /kinect2/sd/image_depth_rect
# /kinect2/sd/points
```

### 错误3: TF警告
```
Warning: TF_REPEATED_DATA ignoring data with redundant timestamp
```
**影响:** 通常不影响功能,只是警告

**解决:**
- 可以忽略
- 或重启demo

---

## 调试技巧

### 1. 可视化点云
在RViz中添加:
- **PointCloud2** display
- Topic: `/kinect2/sd/points`
- Color Transformer: `Axis` 或 `Intensity`

### 2. 可视化检测结果
在RViz中添加:
- **Marker** display
- Topic: `/wpb_home/objects_3d/markers`
- 可以看到检测到的平面和物体

### 3. 查看调试信息
```bash
# 查看物体3D节点输出
rosnode info /wpb_home_objects_3d

# 查看参数
rosparam get /wpb_home_objects_3d
```

---

## 快速测试清单

- [ ] Demo成功启动
- [ ] Gazebo正常显示
- [ ] RViz正常显示
- [ ] 键盘控制响应
- [ ] 点云数据正常 (`/kinect2/sd/points`)
- [ ] 机器人能移动到桌子旁
- [ ] 平面检测成功 (不再显示 "Planes: 0")
- [ ] 检测到桌子和瓶子
- [ ] 抓取功能正常

---

## 总结

**最常见的问题:** 机器人位置不当

**最简单的解决:** 将机器人开到桌子旁边,让Kinect2正对桌面

**如果问题持续:**
1. 检查点云数据
2. 调整检测参数
3. 使用手动抓取命令绕过平面检测