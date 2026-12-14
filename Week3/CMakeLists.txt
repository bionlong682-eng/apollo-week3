cmake_minimum_required(VERSION 3.0.2)
project(beginner_tutorials)

find_package(catkin REQUIRED COMPONENTS
  geometry_msgs
  message_generation
  rospy
  std_msgs
  tf2_ros
  turtlesim
)

add_service_files(FILES AddTwoInts.srv)
generate_messages()
catkin_package(CATKIN_DEPENDS geometry_msgs message_runtime rospy std_msgs tf2_ros turtlesim)

catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  scripts/draw_circle.py
  scripts/add_two_ints_server.py
  scripts/add_two_ints_client.py
  scripts/pose_to_tf.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(DIRECTORY launch rviz urdf worlds
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)
