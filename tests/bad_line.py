"""A bad connection: passes packets on to a host on this computer late, unevenly, or not at all.
python3 tests/bad_line.py 16221 60 20 3     # port to join at, milliseconds each way, how uneven, percent lost"""
import heapq, random, select, socket, sys, time

port, delay, uneven, lost = int(sys.argv[1]), float(sys.argv[2]) / 1000, float(sys.argv[3]) / 1000, float(sys.argv[4]) / 100
front = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
front.bind(("127.0.0.1", port))
backs, queue, n = {}, [], 0
while True:
    wait = max(0, queue[0][0] - time.monotonic()) if queue else 1
    for s in select.select([front, *backs.values()], [], [], wait)[0]:
        try:
            data, who = s.recvfrom(65535)
        except OSError:  # the host is gone
            continue
        if s is front:
            if who not in backs:
                backs[who] = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                backs[who].connect(("127.0.0.1", 16220))
            out = (backs[who], None)
        else:
            out = (front, next(k for k, v in backs.items() if v is s))
        if random.random() >= lost:
            n += 1
            heapq.heappush(queue, (time.monotonic() + delay + random.uniform(0, uneven), n, data, out))
    while queue and queue[0][0] <= time.monotonic():
        _, _, data, (s, to) = heapq.heappop(queue)
        try:
            s.sendto(data, to) if to else s.send(data)
        except OSError:
            pass
