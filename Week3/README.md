# Week3 ROS Noetic 实训

在 Ubuntu 20.04（Focal）和 ROS 1 Noetic 下运行。Gazebo 采用 Classic 11。需要图形会话以运行 Turtlesim、RViz 和 Gazebo 客户端。

## 安装与编译

启用 Noetic 的 [最终快照软件源](https://github.com/osrf/docker_images/blob/master/ros/noetic/ubuntu/focal/ros-core/Dockerfile)，然后安装所需工具。

```bash
sudo apt install build-essential cmake graphviz ros-noetic-ros-base \
  ros-noetic-turtlesim ros-noetic-tf ros-noetic-tf2-tools ros-noetic-rviz \
  ros-noetic-gazebo-ros-pkgs ros-noetic-gazebo-plugins \
  ros-noetic-robot-state-publisher ros-noetic-teleop-twist-keyboard
```

这个目录本身是 `beginner_tutorials` 功能包。复用上周工作空间时，把本目录的内容更新到已有的 `src/beginner_tutorials/`，保留同名包的一份。也可将本目录复制到干净工作空间的 `src/beginner_tutorials/`。

```bash
source /opt/ros/noetic/setup.bash
cd /path/to/catkin_ws
catkin_make
source devel/setup.bash
rosversion -d
rospack find beginner_tutorials
```

下列命令用不同终端运行时，每个终端都先加载 `devel/setup.bash`。启动一个独立的 `roscore` 并保持运行。

## 服务

在第一个终端启动服务端。

```bash
rosrun beginner_tutorials add_two_ints_server.py
```

在第二个终端发起请求。

```bash
rosservice type /add_two_ints
rossrv show beginner_tutorials/AddTwoInts
rosrun beginner_tutorials add_two_ints_client.py -12 37
```

## TF 与 RViz

退出服务端。启动 Turtlesim 和 TF 发布节点，在另一个终端通过方向键控制。启动文件会把 `/use_sim_time` 设为 `false`。

```bash
roslaunch beginner_tutorials turtle_tf.launch
```

```bash
rosrun turtlesim turtle_teleop_key
```

```bash
rosrun tf tf_echo odom base_link
rosrun tf tf_echo odom camera_optical_frame
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo base_link laser
rosrun tf tf_echo base_link imu_link
rosrun tf tf_echo camera_link camera_optical_frame
rosrun tf2_tools view_frames.py
```

用两个配置分别查看同一个场景，两次只需启动一个 RViz 实例。

```bash
pkg=$(rospack find beginner_tutorials)
rosrun rviz rviz -d "$pkg/rviz/turtle_odom.rviz"
rosrun rviz rviz -d "$pkg/rviz/turtle_base.rviz"
```

## Gazebo 四轮车与录包

先结束 Turtlesim、键盘节点、TF 节点和 RViz。保持独立的 `roscore` 运行。

```bash
pkg=$(rospack find beginner_tutorials)
roslaunch beginner_tutorials gazebo_car.launch world_name:="$pkg/worlds/week3.world"
```

在录制终端和键盘控制终端分别运行下列命令。控制终端内按 `i` 直行、`j` 原地左转、`u` 前进并左转、逗号倒车、`k` 停车。录包完成后用 `Ctrl+C` 让 `rosbag record` 完成文件写入。

```bash
rosbag record --lz4 -O week3_drive.bag /cmd_vel /odom /tf /tf_static
```

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py _speed:=0.45 _turn:=0.90 _repeat_rate:=12
```

结束键盘、Gazebo 和它启动的状态发布节点。保持 ROS Master 运行并打开 RViz。在另一个终端回放提交包中的录制文件。

```bash
pkg=$(rospack find beginner_tutorials)
rosparam set /use_sim_time true
rosrun rviz rviz -d "$pkg/rviz/car_replay.rviz"
```

```bash
pkg=$(rospack find beginner_tutorials)
rosbag info "$pkg/bags/week3_drive.bag"
rosbag play --clock --delay=1 "$pkg/bags/week3_drive.bag"
```
