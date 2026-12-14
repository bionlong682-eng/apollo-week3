#!/usr/bin/env python3

import argparse

import rospy
from beginner_tutorials.srv import AddTwoInts

SERVICE = "/add_two_ints"


def int64(value):
    number = int(value)
    if not -(2 ** 63) <= number < 2 ** 63:
        raise argparse.ArgumentTypeError("expected a signed 64-bit integer")
    return number


def main():
    parser = argparse.ArgumentParser(description="Send two integers to the ROS sum service.")
    parser.add_argument("a", type=int64)
    parser.add_argument("b", type=int64)
    args = parser.parse_args(rospy.myargv()[1:])

    rospy.init_node("add_two_ints_client", anonymous=True)
    try:
        rospy.wait_for_service(SERVICE, timeout=10)
        response = rospy.ServiceProxy(SERVICE, AddTwoInts)(args.a, args.b)
    except (rospy.ROSException, rospy.ServiceException) as error:
        rospy.logerr("%s", error)
        return 1
    print(f"Response: {args.a} + {args.b} = {response.sum}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
