# Week3 实验报告

**姓名**　陈仲玉　　**组号**　6　　**学号**　2025020028　　**实验日期**　2026-12-14

## 一、本周任务

1. 定义两整数求和服务，编写服务端与命令行客户端。
2. 把 Turtlesim 的平面位姿接入车体坐标系，建立激光雷达、IMU 和相机的三维 TF 树。
3. 在 RViz 中切换固定帧，比较车体和相机在两种参考系中的位置。
4. 保存并重载 Gazebo 场景，驱动四轮车，录制并独立回放运动。

## 二、实现过程

### 2.1 环境与服务

沿用上周的 Ubuntu 20.04 隔离环境、ROS 1 Noetic 和 `beginner_tutorials` 功能包。补装 TF、RViz、Gazebo Classic 11 和键盘控制工具。使用 `catkin_make` 生成服务类型，再加载 `devel/setup.bash`。完整的依赖和启动命令见[复现说明](README.md)。

[AddTwoInts.srv](srv/AddTwoInts.srv) 的请求含两个 `int64` 字段 `a` 和 `b`，响应含 `int64 sum`。客户端从命令行读取整数、等待 `/add_two_ints` 并发送请求。服务端收到请求后计算总和、返回结果并继续等待。服务名是 `/add_two_ints`，服务类型是 `beginner_tutorials/AddTwoInts`。

### 2.2 车体与传感器 TF

启动 [turtle_tf.launch](launch/turtle_tf.launch)，关闭仿真时间并启动单个 Turtlesim。[`pose_to_tf.py`](scripts/pose_to_tf.py) 订阅 `/turtle1/pose`，将第一帧的 X、Y 作为平移原点，用每帧的偏航角生成四元数，并使用当前 ROS 时间发布 `odom → base_link`。启动文件里的四个 `tf2_ros/static_transform_publisher` 各负责一段静态变换。

| 父坐标系 | 子坐标系 | 平移 (X, Y, Z)，m | 方向 |
| --- | --- | --- | --- |
| `base_link` | `laser` | (0.24, 0.00, 0.20) | 轴向与车体一致 |
| `base_link` | `imu_link` | (-0.05, 0.00, 0.13) | 绕父系 Z 轴正转 90° |
| `base_link` | `camera_link` | (0.20, 0.00, 0.30) | 轴向与车体一致 |
| `camera_link` | `camera_optical_frame` | (0.00, 0.00, 0.00) | X 向右、Y 向下、Z 向前 |

光学帧采用 REP 103 的约定。相对 `camera_link`，光学帧的 +X、+Y、+Z 分别指向 −Y、−Z、+X。启动文件中的四元数按 `(x, y, z, w)` 排列。[REP 103](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst)

### 2.3 RViz 两种固定帧

先设置 Fixed Frame 为 `odom`，添加 TF 和 Axes，并让 Axes 的 Reference Frame 为 `camera_link`。用方向键移动和转动小乌龟，观察车体和相机相对里程计原点一起改变。再使用同一棵 TF 树，将 Fixed Frame 切换成 `base_link`，检查相机沿车体 X 轴向前 0.20 m、沿 Z 轴向上 0.30 m 的安装位姿。两个视图的 Axes 均引用 `camera_link`。

### 2.4 Gazebo 与 rosbag

先关闭 Turtlesim 和 TF 发布，保留 ROS Master。打开只有地面和光源的场景，在 Gazebo 中用 Save World As 保存为 [week3.world](worlds/week3.world)。用 [gazebo_car.launch](launch/gazebo_car.launch) 的 `world_name` 加载保存后的世界，再生成 [四轮车](urdf/week3_car.urdf)。

车体与车轮各有几何外形、碰撞和惯性。车体两侧各有两个连续轮关节，轮距 0.49 m、轮径 0.18 m。初次试跑中，横向摩擦偏大，发出转向指令后车体偏航变化较小。将轮轴方向指定为横向摩擦方向，并降低横向摩擦系数，随后重新录包。滑移转向插件订阅 `/cmd_vel`，输出 `/odom` 并广播 `odom → base_link`。关节状态插件与 Robot State Publisher 提供各车轮的 TF，并将前部标记作为静态帧发布。[Gazebo Noetic 四轮驱动插件](https://github.com/ros-simulation/gazebo_ros_pkgs/blob/noetic-devel/gazebo_plugins/src/gazebo_ros_skid_steer_drive.cpp)

用键盘节点控制小车，按 `i` 前进、`j` 原地左转、`u` 前进并左转、逗号倒车、`k` 停车。下列命令将录包写入当前目录，提交时将录好的文件放入 `bags/`。

```bash
rosbag record --lz4 -O week3_drive.bag /cmd_vel /odom /tf /tf_static
```

| 话题 | 保存的信息 |
| --- | --- |
| `/cmd_vel` | 键盘节点发出的速度指令，类型为 `geometry_msgs/Twist` |
| `/odom` | 车体相对 `odom` 的位姿及速度估计，类型为 `nav_msgs/Odometry` |
| `/tf` | 车体运动及轮关节转动产生的动态坐标变换 |
| `/tf_static` | 前部标记相对车体的固定安装变换 |

录制时，Gazebo 发布 `/clock`，用于核对仿真时间。停车并结束录制后，关闭键盘控制、Gazebo 和状态发布节点，保留独立运行的 ROS Master。

回放时，先执行 `rosparam set /use_sim_time true`，再打开 RViz 的[回放配置](rviz/car_replay.rviz)。将 Fixed Frame 设为 `odom`，启用 TF，让 Odometry 订阅 `/odom`，并将 Keep 设为 300。在另一个终端进入本报告所在目录，执行 `rosbag play --clock --delay=1 bags/week3_drive.bag`。此时由 rosbag 播放节点按录包时间戳发布 `/clock`。

## 三、结果展示

### 3.1 ROS 服务

客户端发送 `-12` 和 `37`，服务端计算并返回 `25`。另测 `7 + (-9) = -2`。当总和超过有符号 64 位整数上限时，服务端返回明确错误，避免把无法用 `int64` 表示的数作为正常响应。

![服务请求和响应](images/01-service.png)

### 3.2 TF 树与 RViz

在同一个 ROS Master 中，检查了车体和相机光学帧相对 `odom` 的变换，以及传感器相对直接父帧的变换。实测读数如下，平移值单位为 m，四元数按 `(x, y, z, w)` 排列。四元数整体变号仍表示同一个旋转。

| 相对变换 | 运动前平移 | 运动后平移 | 运动前四元数 | 运动后四元数 |
| --- | --- | --- | --- | --- |
| `odom → base_link` | (0.000, 0.000, 0.000) | (0.589, 0.690, 0.000) | (0.000, 0.000, 0.000, 1.000) | (0.000, 0.000, 0.419, 0.908) |
| `odom → camera_optical_frame` | (0.200, 0.000, 0.300) | (0.719, 0.842, 0.300) | (-0.500, 0.500, -0.500, 0.500) | (-0.663, 0.245, -0.245, 0.663) |
| `base_link → camera_link` | (0.200, 0.000, 0.300) | (0.200, 0.000, 0.300) | (0.000, 0.000, 0.000, 1.000) | (0.000, 0.000, 0.000, 1.000) |

从 `odom` 到相机光学帧的路径是 `odom → base_link → camera_link → camera_optical_frame`。用 `view_frames.py` 生成的 [TF 树](frames.pdf) 中，只有第一段随车体运动而变化。相机、光学帧、激光雷达和 IMU 的四条安装变换均为静态变换，每个子帧只有一个父帧。

![相机安装偏移及 camera_link 到光学帧的旋转读数](images/02-tf-echo.png)

**以 odom 为固定帧，比较运动前后。** 运动前，车体在原点，相机位于车体前方 0.20 m、上方 0.30 m。运动后，相机光学帧与车体在 `odom` 中的平移之差为 (0.130, 0.152, 0.300) m。水平距离仍约为 0.20 m，水平方向随车体转动，高度差仍为 0.30 m。

![运动前，Fixed Frame 为 odom](images/03-rviz-odom-before.png)

![运动后，Fixed Frame 为 odom](images/03-rviz-odom.png)

**以 base_link 为固定帧，检查相机安装位姿。** 相机刚性固定在车体上，`base_link → camera_link` 的平移始终为 (0.20, 0.00, 0.30) m，两个坐标系的对应轴方向一致。切换固定帧只改变观察基准。

![RViz 的 Fixed Frame 为 base_link](images/04-rviz-base-link.png)

### 3.3 Gazebo 与独立回放

键盘控制的线速度设为 0.45 m/s，角速度设为 0.90 rad/s。录包中的指令依次为停车、直行、原地左转、前进并左转、直行、倒车、停车。

![在重载世界中生成的四轮车](images/05-gazebo-car.png)

![键盘控制终端的速度设置](images/06-gazebo-keyboard.png)

[实录 rosbag](bags/week3_drive.bag) 时长约 11.22 s，共 1,037 条消息，其中 `/cmd_vel` 137 条、`/odom` 337 条、`/tf` 562 条、`/tf_static` 1 条。

![rosbag info 显示的时长、话题和消息数量](images/07-rosbag-info.png)

根据 337 帧里程计数据，车体从约 (0.00, 0.00) m 移动到 (0.50, 1.01) m，偏航角从约 0 rad 变为 2.60 rad。将相邻两帧的平面距离相加，得到行驶总路程约 **3.08 m**。直接计算首尾两帧的位置差，得到起终点直线距离约 **1.12 m**。

回放期间，`/clock` 由 rosbag 播放节点发布。RViz 中的橙色箭头表示历史位置与朝向，原地左转时多个箭头在同一处呈扇形展开。最后连续收到 20 条零速指令，里程计显示车体位置趋于稳定。

![关闭 Gazebo 后，RViz 回放里程计历史](images/08-rviz-bag-replay.png)

[RViz 独立回放录屏](images/09-rviz-playback.webm)

## 四、感悟心得

这次把车体运动和传感器安装分开发布。检查相机的位姿时，先区分是相对里程计坐标系变化，还是传感器相对车体的安装关系变化。回放时也应先确认时间来源。如果同时保留 Gazebo 和 rosbag 两个时钟发布者，RViz 接收的时间基准就可能不一致。把真实运动保存在包里后，可以单独重现和检查里程计轨迹。
