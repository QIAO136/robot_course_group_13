# WPR 机器人建图、导航与抓取仿真软件包

## 1. 项目基本信息

- **组号**：第13组
- **作业名称**：移动机器人 SLAM 建图、自主导航与物品抓取
- **项目名称**：wpr_slam_nav_grasp
- **GitHub 用户名**：QIAO136
- **GitHub 邮箱**：858229938@qq.com
- **GitHub 仓库**：https://github.com/QIAO136/robot_course_group_13
- **ROS 版本**：ROS Noetic（ROS1）
- **适配机器人**：启智 ROS 机器人（WPB） / 启明1 服务机器人（WPR1）

---

## 2. 开源声明与原创说明（重要）

### 2.1 项目性质

本项目为 **课程作业的开源项目复现与学习实践**，非原创开发。所使用的核心代码来自以下开源项目，本组在此基础上完成环境搭建、编译运行、功能验证与参数调优。

### 2.2 上游开源项目来源

本仓库包含的三个软件包均来自 GitHub 用户 [6-robot](https://github.com/6-robot) 的开源项目，原仓库地址如下：

| 软件包 | 上游仓库 | 许可证 | 用途 |
|--------|---------|--------|------|
| `wpr_simulation` | https://github.com/6-robot/wpr_simulation | GPL-3.0 | 仿真环境与 launch 文件 |
| `wpb_home` | https://github.com/6-robot/wpb_home | GPL-3.0 | 机械臂抓取行为节点 |
| `waterplus_map_tools` | https://github.com/6-robot/waterplus_map_tools | GPL-3.0 | 地图编辑工具 |

上述软件包的原始作者保留全部著作权。本仓库基于 GPL-3.0 协议复用上述代码。

### 2.3 本组（第13组）完成的工作

本组未对上游核心算法代码进行修改，完成的工作为**学习性复现与实践验证**，具体包括：

1. **环境搭建**：在 Ubuntu 20.04 + ROS Noetic 环境下完成依赖安装、工作空间创建与编译；
2. **功能复现**：按照上游项目文档，成功运行 SLAM 建图、自主导航、物品抓取三大功能；
3. **参数学习与调优**：理解 Gmapping 粒子滤波参数（`particles`、`minimumScore`、`linearUpdate`、`angularUpdate`）的含义，并记录默认值与调优建议；
4. **文档撰写**：编写本 README，整理完整的安装、运行、验证流程，便于他人复现；
5. **运行验证**：完成建图、导航、抓取的实测验证，并记录运行结果与常见问题。

> 说明：上游 launch 文件 `wpb_gmapping.launch` 默认使用 Gmapping 内置参数（`particles` 默认 30），本组在复现过程中学习了参数含义，但未修改上游默认配置即完成运行。

---

## 3. 软件包功能说明

本软件包基于 Gazebo 仿真环境，完成轮式移动机器人的 **SLAM 建图、自主导航与机械臂物品抓取** 全流程任务。

**解决什么问题**：在没有真实硬件的情况下，通过仿真验证机器人的环境感知、地图构建、路径规划与抓取能力。

**主要功能**：
1. **SLAM 建图**：使用 Gmapping（Rao-Blackwellized 粒子滤波）算法，结合激光雷达与里程计数据，构建室内二维栅格地图。
2. **自主导航**：基于已建地图，使用 move_base 框架（全局规划 + 局部避障）实现机器人从起点到目标点的自主移动。
3. **物品抓取**：通过 Kinect 深度相机识别桌面物体，控制机械臂完成抓取动作。

**主要方法**：
- 建图：Gmapping 粒子滤波 SLAM
- 导航：move_base（global_planner + 局部规划）+ AMCL 定位
- 抓取：点云物体三维检测 + 机械臂关节轨迹规划

**输入**：激光雷达扫描数据 `/scan`、里程计 `/odom`、深度相机点云 `/kinect2/sd/points`、手柄/键盘遥控指令、导航目标点。

**输出**：二维栅格地图（`.pgm` + `.yaml`）、RViz 可视化、导航轨迹、抓取动作执行结果。

**适用场景**：室内服务机器人仿真教学与算法验证，如 RoboCup@Home 家庭场景。

---

## 4. 文件目录说明

软件包整体放在 ROS 工作空间的 `src/` 下，目录结构如下：

```
robot_course_group_13/
├── README.md                   # 本说明文件
├── .gitignore                  # Git 忽略规则
└── src/                        # ROS 工作空间源码
    ├── wpr_simulation/         # 仿真环境与 launch 文件（核心软件包）
    │   ├── launch/             # 各功能启动文件
    │   │   ├── wpb_gmapping.launch        # 启智机器人 Gmapping 建图
    │   │   ├── wpr1_gmapping.launch       # 启明1 机器人 Gmapping 建图
    │   │   ├── wpb_navigation.launch      # 启智机器人导航
    │   │   ├── wpr1_navigation.launch     # 启明1 机器人导航
    │   │   ├── wpb_table.launch           # 抓取场景（桌子+瓶子+机械臂）
    │   │   ├── wpb_home_controllers.launch# 机械臂控制器加载
    │   │   └── wpb_simple.launch          # 简单仿真场景
    │   ├── worlds/             # Gazebo 世界文件（robocup_home.world 等）
    │   ├── models/             # 机器人与物体模型（.urdf/.model）
    │   ├── rviz/               # RViz 配置文件（slam.rviz/nav.rviz/grab.rviz）
    │   ├── config/             # 导航与代价地图参数配置
    │   ├── scripts/            # 安装脚本与 Python 示例
    │   │   └── install_for_noetic.sh
    │   ├── meshes/             # 机器人三维网格
    │   ├── maps/               # 预建地图文件
    │   ├── CMakeLists.txt
    │   └── package.xml
    ├── wpb_home/               # 抓取行为节点（抓取必需）
    │   ├── wpb_home_behaviors/ # 抓取服务端/物体识别/抓取动作节点
    │   ├── wpb_home_tutorials/ # 抓取客户端
    │   └── wpb_home_bringup/   # 机械臂配置 wpb_home.yaml
    └── waterplus_map_tools/    # 地图编辑工具
```

**说明**：
- **主程序入口**：各 `launch/*.launch` 文件，通过 `roslaunch` 启动。
- **参数文件**：`wpr_simulation/config/`（导航参数）、`wpb_home_bringup/config/wpb_home.yaml`（机械臂参数）。
- **输入数据**：仿真环境由 `worlds/` 中的世界文件提供，无需额外输入文件。
- **运行结果**：地图保存在用户指定路径（默认 `~/map`）；可视化结果在 RViz 与 Gazebo 窗口显示。
- **用户可修改**：`launch/` 中的参数、`config/` 中的导航配置、`wpb_home.yaml`。
- **程序自动生成**：保存的地图文件（`map.pgm`、`map.yaml`）。

---

## 5. 运行环境

经测试的运行环境如下：

- **操作系统**：Ubuntu 20.04 LTS（64 位）
- **ROS 版本**：ROS Noetic Ninjemys
- **编程语言**：C++17 / Python 3.8
- **仿真平台**：Gazebo 11.0
- **可视化工具**：RViz 1.14
- **构建系统**：catkin（catkin_make）
- **是否需要特定硬件**：不需要。纯仿真运行，无需真实机器人或传感器硬件。
  - 可选：手柄（joystick，`/dev/input/js0`）用于遥控建图；若无手柄可用键盘遥控替代。

**说明**：本软件包为 ROS1 项目，不兼容 ROS2。仅在 Ubuntu 20.04 + ROS Noetic 上测试通过。

---

## 6. 依赖安装方法

### 5.1 获取源码

**方式一：从本仓库克隆**

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src

# 使用 SSH（推荐）
git clone git@github.com:QIAO136/robot_course_group_13.git
# 或使用 HTTPS
# git clone https://github.com/QIAO136/robot_course_group_13.git
```

若使用 SSH 克隆，需先在 GitHub 账户（QIAO136）中添加本机 SSH 公钥（Settings → SSH and GPG keys → New SSH key）。

**方式二：直接获取三个原始软件包**

```bash
cd ~/catkin_ws/src
git clone https://github.com/6-robot/wpr_simulation.git
git clone https://github.com/6-robot/wpb_home.git
git clone https://github.com/6-robot/waterplus_map_tools.git
```

> 若 GitHub 访问慢，可使用国内镜像：
> ```bash
> git clone https://gitcode.com/gh_mirrors/wp/wpr_simulation.git
> ```

### 5.2 安装 ROS 依赖

```bash
# 确保已安装 ROS Noetic 基础环境
# 若未安装，参见 http://wiki.ros.org/noetic/Installation/Ubuntu

# 进入各软件包脚本目录，执行安装脚本
cd ~/catkin_ws/src/wpr_simulation/scripts
./install_for_noetic.sh

cd ~/catkin_ws/src/wpb_home/wpb_home_bringup/scripts
./install_for_noetic.sh

cd ~/catkin_ws/src/waterplus_map_tools/scripts
./install_for_noetic.sh
```

各 `install_for_noetic.sh` 脚本会自动安装 Gmapping、navigation、joy、teleop_twist_keyboard、xacro 等所需 ROS 功能包依赖。

### 5.3 ROS 功能包依赖一览

| 依赖包 | 用途 | 安装方式 |
|--------|------|---------|
| `gmapping` | SLAM 建图算法 | 随 install 脚本安装 |
| `navigation` / `move_base` | 自主导航框架 | 随 install 脚本安装 |
| `amcl` | 自适应蒙特卡洛定位 | 随 navigation 安装 |
| `gazebo_ros` | Gazebo 仿真接口 | 随 ROS Noetic 完整版安装 |
| `joy` | 手柄遥控 | 随 install 脚本安装 |
| `xacro` | URDF 模型解析 | 随 install 脚本安装 |
| `teleop_twist_keyboard` | 键盘遥控（无手柄时） | `sudo apt install ros-noetic-teleop-twist-keyboard` |

### 5.4 编译工作空间

```bash
cd ~/catkin_ws
catkin_make
```

编译成功后应无报错，`devel/` 目录生成 setup 文件。

### 5.5 加载环境

每次打开新终端需先执行：

```bash
source ~/catkin_ws/devel/setup.bash
```

建议将该命令追加到 `~/.bashrc` 以免每次手动执行：

```bash
echo "source ~/catkin_ws/devel/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

---

## 7. 运行前配置

### 6.1 环境加载

确保每打开一个新终端都已完成：

```bash
source ~/catkin_ws/devel/setup.bash
```

### 6.2 建图参数配置（可选）

本软件包的 `wpb_gmapping.launch` 默认使用 Gmapping 内置参数（粒子数 `particles` 默认 30）。如需调参，可在 `launch/wpb_gmapping.launch` 的 gmapping 节点中添加参数，例如：

```xml
<node pkg="gmapping" type="slam_gmapping" name="slam_gmapping">
  <param name="particles" value="80"/>
  <param name="minimumScore" value="100"/>
  <param name="linearUpdate" value="0.5"/>
  <param name="angularUpdate" value="0.2"/>
</node>
```

参数说明：

| 参数 | 含义 | 建议范围 |
|------|------|---------|
| `particles` | 粒子滤波粒子数 | 30 ~ 200 |
| `minimumScore` | 扫描匹配最低分 | 50 ~ 200 |
| `linearUpdate` | 线性更新阈值（m） | 0.5 ~ 1.0 |
| `angularUpdate` | 角度更新阈值（rad） | 0.2 ~ 0.5 |

> 默认参数可直接使用，无需修改即可完成建图。仅在建图效果不佳时调整。

### 6.3 遥控方式选择

- **有手柄**：将手柄连接至 `/dev/input/js0`，建图 launch 会自动启动 `joy_node`。
- **无手柄**：使用键盘遥控，建图时另开终端执行 `rosrun teleop_twist_keyboard teleop_twist_keyboard.py`。

### 6.4 路径说明

本软件包所有路径均使用 ROS 工作空间相对路径（通过 `$(find 包名)` 定位），不依赖个人电脑绝对路径。用户只需保证工作空间编译成功即可。

---

## 8. 完整运行流程

> 以下流程按实际执行顺序排列，每条命令可直接复制执行。以 **启智机器人（WPB）** 为主；启明1（WPR1）的对应命令见各步骤注释。

### 流程一：SLAM 建图

**步骤 1：加载环境**

```bash
source ~/catkin_ws/devel/setup.bash
```

**步骤 2：启动建图**

```bash
# 启智机器人
roslaunch wpr_simulation wpb_gmapping.launch

# 启明1 机器人（二选一）
# roslaunch wpr_simulation wpr1_gmapping.launch
```

启动后会出现 Gazebo 仿真窗口（含机器人和室内场景）与 RViz 窗口（显示栅格地图）。

**步骤 3：遥控机器人移动建图**

若有手柄，推动摇杆控制机器人移动；若无手柄，**新开终端**：

```bash
source ~/catkin_ws/devel/setup.bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

控制机器人遍历整个环境，直至 RViz 中地图覆盖完整区域。

> 等待 RViz 中地图不再随移动变化，表示建图完成。

**步骤 4：保存地图**

新开终端：

```bash
source ~/catkin_ws/devel/setup.bash
rosrun map_server map_saver -f ~/map
```

将在 `~/` 目录生成 `map.pgm`（地图图像）和 `map.yaml`（地图元数据）。

**步骤 5：停止建图**

在建图终端按 `Ctrl + C` 关闭 `roslaunch`。

---

### 流程二：自主导航

**步骤 1：加载环境**

```bash
source ~/catkin_ws/devel/setup.bash
```

**步骤 2：启动导航**

```bash
# 启智机器人（使用上一步保存的地图）
roslaunch wpr_simulation wpb_navigation.launch

# 启明1 机器人
# roslaunch wpr_simulation wpr1_navigation.launch
```

> 注意：导航 launch 默认加载 `wpr_simulation/maps/` 目录下的预置地图。若要使用自己保存的地图，需修改 launch 文件中 `map_server` 的地图路径，或将 `~/map.yaml` 与 `~/map.pgm` 复制到 `wpr_simulation/maps/` 目录并修改 launch 中的地图文件名。

启动后 RViz 显示地图、机器人模型、代价地图与 AMCL 粒子。

**步骤 3：设置初始位姿**

在 RViz 中点击顶部工具栏 **"2D Pose Estimate"**，在地图上机器人实际位置处点击并拖动设定朝向。AMCL 粒子会收敛到机器人位置。

**步骤 4：发送导航目标**

在 RViz 中点击 **"2D Nav Goal"**，在地图上目标位置点击并拖动设定目标朝向。机器人将自动规划路径并移动。

**步骤 5：停止导航**

在导航终端按 `Ctrl + C`。

---

### 流程三：物品抓取

> 抓取功能依赖 `wpb_home` 软件包，请确保已按第 5 节完成克隆与编译。

**步骤 1：加载环境**

```bash
source ~/catkin_ws/devel/setup.bash
```

**步骤 2：启动抓取场景**

```bash
roslaunch wpr_simulation wpb_table.launch
```

该 launch 会自动启动以下内容：
- Gazebo 场景：桌子、红色瓶子、绿色瓶子、带机械臂的 WPB 机器人
- 机械臂控制器
- 抓取服务节点 `wpb_home_grab_server`
- 物体三维识别节点 `wpb_home_objects_3d`（订阅 `/kinect2/sd/points`）
- 抓取动作执行节点 `wpb_home_grab_action`
- RViz（使用 `grab.rviz` 配置）

> 等待 Gazebo 与 RViz 均加载完成，终端显示控制器已启动且无红色报错后，再执行下一步。

**步骤 3：发送抓取指令**

新开终端：

```bash
source ~/catkin_ws/devel/setup.bash
rosrun wpb_home_tutorials wpb_home_grab_client
```

机器人机械臂将识别桌面物体并执行抓取动作。

**步骤 4：停止抓取**

在两个终端分别按 `Ctrl + C` 关闭 `wpb_home_grab_client` 与 `wpb_table.launch`。

---

## 9. 输入说明

| 输入项 | 格式 / 话题 | 位置 / 来源 | 说明 |
|--------|------------|------------|------|
| 激光雷达数据 | `sensor_msgs/LaserScan` | 话题 `/scan`（Gazebo 仿真） | Gmapping 建图与导航避障输入 |
| 里程计数据 | `nav_msgs/Odometry` | 话题 `/odom`（Gazebo 仿真） | 机器人位姿估计 |
| 深度相机点云 | `sensor_msgs/PointCloud2` | 话题 `/kinect2/sd/points` | 物体三维识别输入 |
| 地图文件 | `.pgm` + `.yaml` | `~/map.*` 或 `wpr_simulation/maps/` | 导航所需预建地图 |
| 遥控指令 | `geometry_msgs/Twist` | 话题 `/cmd_vel` | 手柄或键盘控制机器人移动 |
| 导航目标 | `geometry_msgs/PoseStamped` | RViz "2D Nav Goal" 工具 | 导航目标点 |
| 导航参数 | YAML | `wpr_simulation/config/` | 代价地图与规划器参数 |
| 机械臂参数 | YAML | `wpb_home_bringup/config/wpb_home.yaml` | 机械臂关节配置 |

**是否提供示例输入**：是。仿真环境与地图均已内置，无需用户额外准备输入文件。

**是否需要用户交互**：
- 建图：需用户遥控机器人移动。
- 导航：需用户在 RViz 中设置初始位姿与导航目标。
- 抓取：需用户执行 `wpb_home_grab_client` 命令触发抓取。

**是否需要外部设备输入**：否。所有传感器数据由 Gazebo 仿真提供；手柄为可选项。

---

## 10. 输出说明

| 输出内容 | 格式 | 文件名 / 位置 | 说明 |
|---------|------|--------------|------|
| 栅格地图图像 | PNG/PGM | `~/map.pgm` | 建图保存的二维占据栅格地图 |
| 地图元数据 | YAML | `~/map.yaml` | 地图分辨率、原点、占据阈值等 |
| 建图实时可视化 | RViz 窗口 | 屏幕显示 | 实时栅格地图与粒子分布 |
| 导航可视化 | RViz 窗口 | 屏幕显示 | 全局路径、局部路径、代价地图、AMCL 粒子 |
| 抓取可视化 | Gazebo + RViz 窗口 | 屏幕显示 | 机械臂运动与抓取过程 |
| 物体识别结果 | `screen` 日志 | 终端输出 | `wpb_home_objects_3d` 打印识别到的物体坐标 |

**是否覆盖已有文件**：执行 `map_saver` 时若 `~/map.pgm`、`~/map.yaml` 已存在将被覆盖。建议每次建图使用不同文件名，如 `rosrun map_server map_saver -f ~/map_v2`。

**是否包含可视化结果**：是。RViz 与 Gazebo 均提供实时可视化。

---

## 11. 运行成功的判断标准

### 建图成功

1. 终端无持续红色报错，Gmapping 节点正常运行；
2. RViz 中出现不断扩展的栅格地图，墙壁轮廓清晰；
3. 机器人移动后地图能正确反映环境结构，无明显错位/重影；
4. `map_saver` 执行后 `~/map.pgm` 与 `~/map.yaml` 成功生成；
5. 打开 `map.pgm` 可见完整室内地图。

### 导航成功

1. 终端无持续报错，`move_base` 节点正常运行；
2. RViz 中设置 "2D Pose Estimate" 后，AMCL 粒子收敛到机器人位置；
3. 设置 "2D Nav Goal" 后，机器人自动规划并沿路径移动；
4. 机器人能避开障碍物到达目标点，无碰撞；
5. 到达目标后终端显示 "Goal reached" 或类似信息。

### 抓取成功

1. Gazebo 中桌面出现桌子、红瓶、绿瓶，机械臂机器人模型加载完整；
2. 终端显示控制器加载成功，`wpb_home_objects_3d` 识别到物体坐标；
3. 执行 `wpb_home_grab_client` 后，机械臂开始运动；
4. 机械臂成功靠近并抓取目标物体；
5. 抓取过程中无关节报错或规划失败。

---

## 12. 常见问题

### 问题 1：`roslaunch` 提示找不到软件包

```
Resource not found: wpr_simulation
```

**解决方法**：
- 确认已执行 `source ~/catkin_ws/devel/setup.bash`；
- 确认 `catkin_make` 编译成功无报错；
- 确认软件包克隆在 `~/catkin_ws/src/` 目录下。

### 问题 2：Gazebo 启动黑屏或卡住

**解决方法**：
- 首次启动 Gazebo 需下载模型库，耐心等待；
- 关闭 Gazebo 后重新执行 launch；
- 若仍卡住，执行 `killall gzserver gzclient` 后重试。

### 问题 3：建图时地图错位或重影

**解决方法**：
- 降低移动速度，避免急转弯；
- 调小 `angularUpdate`（如改为 0.2 rad），转弯时更新更密集；
- 调高 `minimumScore`（如改为 100），减少扫描误匹配；
- 确认里程计与激光雷达 TF 树完整（`rosrun tf view_frames`）。

### 问题 4：导航时机器人原地不动或报 "no path"

**解决方法**：
- 检查是否已用 "2D Pose Estimate" 设置初始位姿；
- 确认目标点在地图自由空间内，未被代价地图膨胀层覆盖；
- 检查 `config/` 中代价地图参数 `inflation_radius` 是否过大。

### 问题 5：抓取时提示找不到 `wpb_home_tutorials` 或 `wpb_home_behaviors`

```
[rospack] Error: package 'wpb_home_tutorials' not found
```

**解决方法**：
- 确认已克隆 `wpb_home` 仓库：`git clone https://github.com/6-robot/wpb_home.git`；
- 确认已执行 `wpb_home_bringup/scripts/install_for_noetic.sh`；
- 重新 `catkin_make` 并 `source devel/setup.bash`。

### 问题 6：`git push` 报 `GnuTLS recv error` 或 `Authentication failed`

**解决方法**：
- 该错误为网络不稳定或使用密码登录导致；
- 推荐改用 SSH 方式推送：生成密钥 `ssh-keygen -t ed25519 -C "858229938@qq.com"`，将 `~/.ssh/id_ed25519.pub` 公钥添加到 GitHub（Settings → SSH and GPG keys）；
- 将远程地址改为 `git@github.com:QIAO136/robot_course_group_13.git`。

### 问题 7：手柄遥控无反应

**解决方法**：
- 确认手柄已连接：`ls /dev/input/js*`；
- 确认权限：`sudo chmod a+rw /dev/input/js0`；
- 无手柄时改用键盘遥控：`rosrun teleop_twist_keyboard teleop_twist_keyboard.py`。

### 问题 8：版本不兼容

**解决方法**：
- 本软件包仅在 Ubuntu 20.04 + ROS Noetic 上测试通过；
- 若使用 Ubuntu 18.04 + ROS Melodic，改用 `scripts/install_for_melodic.sh`；
- Ubuntu 16.04 + ROS Kinetic 使用 `scripts/install_for_kinetic.sh`；
- 不支持 ROS2，请勿在 ROS2 环境运行。

---

## 附：程序停止方式

- 任意 `roslaunch` / `rosrun` 终端：按 `Ctrl + C` 停止对应节点；
- 若 Gazebo 未正常退出：执行 `killall gzserver gzclient`；
- 若需停止全部 ROS 节点：执行 `rosnode kill -a`。
