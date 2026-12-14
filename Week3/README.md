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

每个新终端都先执行 `source /opt/ros/noetic/setup.bash` 和 `source /path/to/catkin_ws/devel/setup.bash`，将路径替换为自己的工作空间路径。单独开一个终端运行 `roscore`，一直保留到回放结束。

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

退出服务端。启动文件会先把 `/use_sim_time` 设为 `false`，再启动单个 Turtlesim 和 TF 发布节点。

```bash
roslaunch beginner_tutorials turtle_tf.launch
```

在另一个终端启动键盘控制。先让小乌龟静止，等下面的 `tf_echo` 显示初始位姿后，再在键盘终端按方向键。

```bash
rosrun turtlesim turtle_teleop_key
```

在查询终端逐条运行以下命令。每条 `tf_echo` 都会持续输出，读完用 `Ctrl+C` 结束当前查询。运动前后各记录一次前两条的读数，再查四条静态变换。最后一条命令在当前目录生成 `frames.pdf`，可在临时目录中执行以保留原图。

```bash
rosrun tf tf_echo odom base_link
rosrun tf tf_echo odom camera_optical_frame
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo base_link laser
rosrun tf tf_echo base_link imu_link
rosrun tf tf_echo camera_link camera_optical_frame
rosrun tf2_tools view_frames.py
```

保持上述 TF 节点运行。先打开 `turtle_odom.rviz`，在键盘终端移动和转动小乌龟，观察 `base_link` 和 `camera_link`。关闭 RViz 后再运行第二条 `rosrun` 命令，改用 `base_link` 观察相机。两个配置的 Axes 均引用 `camera_link`。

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

在录制终端检查仿真时钟。看到时间连续更新后，在当前目录下为本次录制新建一个文件夹。保留这个终端，回放时会用到变量 `bag`。

```bash
rostopic echo -n 2 /clock
bag_dir=$(mktemp -d "$PWD/week3-drive.XXXXXX")
bag="$bag_dir/week3_drive.bag"
echo "$bag"
rosbag record --lz4 -O "$bag" /cmd_vel /odom /tf /tf_static
```

在另一个终端启动键盘控制。按 `i` 直行、`j` 原地左转、`u` 前进并左转、逗号倒车、`k` 停车。

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py _speed:=0.45 _turn:=0.90 _repeat_rate:=12
```

停车后，在录制终端按 `Ctrl+C` 并等文件写入完成。随后关闭键盘节点和 Gazebo 的 launch 进程，连同状态发布节点一起退出，保留独立的 ROS Master。

## 在 RViz 中独立回放

在 RViz 终端设置仿真时间并打开回放配置。若直接查看提交的样例，只需先启动独立的 `roscore` 并加载工作空间环境，就可以从这里开始。

```bash
pkg=$(rospack find beginner_tutorials)
rosparam set /use_sim_time true
rosrun rviz rviz -d "$pkg/rviz/car_replay.rviz"
```

**回放刚录的文件**。回到刚才的录制终端，先检查文件路径和话题，再开始播放。

```bash
rosbag info "$bag"
rosbag play --clock --delay=1 "$bag"
```

**回放本次提交的样例**。在另一个已加载工作空间的终端运行下面的命令。两种回放任选一种，同时只运行一个播放进程。

```bash
pkg=$(rospack find beginner_tutorials)
rosbag info "$pkg/bags/week3_drive.bag"
rosbag play --clock --delay=1 "$pkg/bags/week3_drive.bag"
```

播放期间可在空闲终端执行 `rostopic info /clock`，核对发布者是 rosbag 播放节点。在 RViz 中确认 Fixed Frame 为 `odom`、Recorded odometry 的 Topic 为 `/odom`、Keep 为 300，观察橙色箭头逐步形成轨迹。
