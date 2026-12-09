#!/usr/bin/env python3
"""扫描局域网里的电视 IP（DHCP 会漂移），并探测 5555/8080 端口。零第三方依赖。"""
import subprocess
import socket
import sys

# 已知历史 IP 优先探测，再扫整个 192.168.1.0/24
KNOWN = ["192.168.1.100", "192.168.1.102", "192.168.1.103"]
PORTS = [5555, 8080]


def ping(ip):
    r = subprocess.run(["ping", "-n", "1", "-w", "400", ip],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    # Windows 中文 ping 输出用 UTF-8 解码会报错，必须 gbk
    out = r.stdout.decode("gbk", "ignore")
    return "TTL=" in out


def port_open(ip, port, timeout=0.6):
    s = socket.socket()
    s.settimeout(timeout)
    try:
        s.connect((ip, port))
        return True
    except Exception:
        return False
    finally:
        s.close()


def check(ip):
    if not ping(ip):
        return None
    opens = [p for p in PORTS if port_open(ip, p)]
    return opens


def main():
    found = []
    targets = list(dict.fromkeys(KNOWN + ["192.168.1.%d" % i for i in range(1, 255)]))
    print("扫描中（已知 IP 优先）...")
    for ip in targets:
        opens = check(ip)
        if opens is not None:
            found.append((ip, opens))
            print("  ALIVE %-16s 开放端口: %s" % (ip, opens or "无"))
    print("\n结果：")
    for ip, opens in found:
        tag = ""
        if 5555 in opens:
            tag += " [ADB可连]"
        if 8080 in opens:
            tag += " [守护在跑]"
        print("  %s%s" % (ip, tag))
    if not found:
        print("  没找到在线设备。确认电视已开机、同一 WiFi，刚开机可等一会重扫。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
