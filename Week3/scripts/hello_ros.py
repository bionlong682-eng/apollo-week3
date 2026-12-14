#!/usr/bin/env python3

import rospy


def main():
    rospy.init_node("hello_ros")
    rospy.loginfo("Hello, ROS Noetic!")


if __name__ == "__main__":
    main()
