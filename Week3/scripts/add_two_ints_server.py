#!/usr/bin/env python3

import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse

SERVICE = "/add_two_ints"
MIN_INT64 = -(2 ** 63)
MAX_INT64 = 2 ** 63 - 1


def add(request):
    total = request.a + request.b
    if not MIN_INT64 <= total <= MAX_INT64:
        raise rospy.ServiceException("sum is outside the signed int64 range")
    rospy.loginfo("Request: %d + %d = %d", request.a, request.b, total)
    return AddTwoIntsResponse(sum=total)


def main():
    rospy.init_node("add_two_ints_server")
    rospy.Service(SERVICE, AddTwoInts, add)
    rospy.loginfo("Ready: %s", SERVICE)
    rospy.spin()


if __name__ == "__main__":
    main()
