
import sys, os
import signal, threading, queue

from .capture import *
from .packet import Packet
from .consumer import Pcap2Har
from .writer import HAR

tag = sys.argv[1] if len(sys.argv) > 1 else 'any'
ports = sys.argv[2:] if len(sys.argv) > 2 else ['8080','9011','9021']

device = PCAP_DEVICE # capture.py expects 'any'
filter = ip_tcp_port_filter(ports) # ip and tcp and port ( x or y ... )

err = cbuf(PCAP_ERRBUF_SIZE)

rc = pcap_init(0, err)
if rc: 
  print('pcap_init: %s' % err.value)
  sys.exit(1)
##

ch = pcap_create(cbuf(device), err)
if not ch:
  print('pcap_create: %s' % err.value)
  sys.exit(2)
##

rc = pcap_set_immediate_mode(ch,1)
if rc: print('pcap_set_immediate_mode',rc)

rc = pcap_activate(ch)
if rc: print('pcap_activate',rc)

bpf = bpf_program()
rc = pcap_compile(ch, pointer(bpf), cbuf(filter), 1, PCAP_NETMASK_UNKNOWN)
if rc:
  print('pcap_compile:',rc)
  sys.exit(3)
##
pcap_setfilter(ch, pointer(bpf))

dlt = pcap_datalink(ch)
ver = pcap_lib_version()
print('%s DLT=%d' % (cstr(ver), dlt))

HAR.begin(tag) ## <tag>_<timestamp>.har
p2h = Pcap2Har()
que = queue.Queue(maxsize=64)

def bg():
  print('ready:', device, filter, '@', threading.get_ident())
  ##
  h = pcap_pkthdr()
  d = pcap_next(ch, byref(h))
  while d:
    # ignore short packets, not ETHERNET+IP packets, not TCP packets
    if h.caplen > 54 and ether_type(d) == ETHERTYPE_IP and ip_p(d) == IPPROTO_TCP:
      # print('capture',d[28:50])
      t = ip_tcp(d)
      que.put( Packet(
        h.ts.tv_sec, h.ts.tv_usec,  ## packet timestamp
        ip_src(d), th_sport(t,d),   ## source ip, port
        ip_dst(d), th_dport(t,d),   ## destination ip, port
        th_seq(t,d), th_ack(t,d),   ## tcp sequence number, ack
        th_flags(t,d),              ## tcp flags
        d[tcp_data(t,d):h.caplen]   ## application data
      ))
      # TODO: check for incomplete packets; h.caplen != hdr.len
      #       check that h.ts is ascending
    else:
      print('skip',d[0:16])
    ##
    d = pcap_next(ch, byref(h))
  ##
  print('done:', que.empty())
  que.put(None) # expect no more

def fg():
  print('ready: pid=%d' % os.getpid())
  pkt = que.get()
  while pkt:
    que.task_done()
    p2h.accept(pkt) # NOTE: assumes packets are delivered in 'correct' sequence
    pkt = que.get()
  ##
  print('done:', que.qsize())

def signal_handler(signum, frame):
  pcap_breakloop(ch) # on Ctrl-C
  sys.stdout.write('\n')

signal.signal(signal.SIGINT, signal_handler)

th = threading.Thread(target=bg)
th.daemon = True
th.start()
fg() ## main loop
th.join()

pcap_close(ch)

p2h.finish()
HAR.finish()

