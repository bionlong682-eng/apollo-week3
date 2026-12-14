# Week3 实验报告（草稿）

**姓名**　陈仲玉　　**组号**　6　　**学号**　2025020028

## 一、本周任务

练习自定义 ROS 服务、车体与传感器的 TF、RViz 参考系对比，以及 Gazebo 四轮车的控制和运动回放。

## 二、实现过程

在上周的 `beginner_tutorials` 包中增加 `AddTwoInts.srv`，让 Catkin 生成服务类型。使用 Turtlesim 的位姿发布 `odom → base_link`，单独声明激光雷达、IMU 和相机的固定安装变换。RViz 使用相同的 TF 树，切换 `odom` 与 `base_link` 作为参考系。

四轮车使用 URDF 和 Gazebo 的滑移转向插件。录制控制指令、里程计和 TF，关闭仿真后让 rosbag 提供回放时钟。

## 三、结果展示

核对服务响应、运动前后的相对位姿、两种 RViz 视角以及包内实际话题。运行截图和实测结果见[最终报告](team_陈仲玉_week3_final.md)。

## 四、感悟心得

检查 TF 时应同时看坐标系名称和它的父坐标系。回放时应确认 `/clock` 的发布者已从 Gazebo 切换到 rosbag 播放节点。
