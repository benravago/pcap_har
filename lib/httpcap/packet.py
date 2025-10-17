
'''
  Represents a captured packet

  Members:
    ts = timestamp as a floating point number
    src = source ip address + tcp port
    dst = destination ip address + tcp port
    seq, ack, flags = tcp header fields
    body = data from TCP segment
'''
class Packet():
  def __init__(self,
    sec, usec,         # pcap_pkthdr.timeval
    saddr, sport,      # iphdr.saddr, tcphdr.th_sport
    daddr, dport,      # iphdr.daddr, tcphdr.th_dport
    seq, ack, flags,   # tcphdr.th_{seq,ack,flags}
    data               # pcap payload
  ):
    self.ts = float('%d.%06d' % (sec,usec))
    self.src = '%d.%d.%d.%d:%d' %(saddr[0],saddr[1],saddr[2],saddr[3],sport)
    self.dst = '%d.%d.%d.%d:%d' %(daddr[0],daddr[1],daddr[2],daddr[3],dport)
    self.seq = seq
    self.ack = ack
    self.flags = flags
    self.body = data

# TCP control flags

TH_FIN  = 0x01  # end of data
TH_SYN  = 0x02  # synchronize sequence numbers
TH_RST  = 0x04  # reset connection
TH_PUSH = 0x08  # push
TH_ACK  = 0x10  # acknowledgment number set
TH_URG  = 0x20  # urgent pointer set

