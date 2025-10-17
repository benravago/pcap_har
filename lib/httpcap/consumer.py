
from collections import OrderedDict

from .content import HttpType, is_request
from .packet import TH_FIN, TH_SYN, TH_ACK
from .parser import HttpParser

class Stream():

  def __init__(self):
    self.receive_buf = []
    self.last_ack = 0
    self.FIN = False

  def append_packet(self, packet):
    if packet.seq >= self.last_ack and packet.body:
      self.receive_buf.append(packet)

  def retrieve_packet(self, ack):
    if ack <= self.last_ack:
      return None
    ##
    self.last_ack = ack
    data = []
    new_buf = []
    for packet in self.receive_buf:
      if packet.seq < ack:
        data.append(packet)
      else:
        new_buf.append(packet)
    ##
    self.receive_buf = new_buf
    if len(data) <= 1:
      return data
    ##
    data.sort(key=lambda pac: pac.seq)
    new_data = []
    last_packet_seq = None
    for packet in data:
      if packet.seq != last_packet_seq:
        last_packet_seq = packet.seq
        new_data.append(packet)
    ##
    return new_data


class Connection():

  def __init__(self, packet):
    self.up_stream = Stream()
    self.down_stream = Stream()
    self.client_key = packet.src
    self.is_http = None
    self.http_parser = HttpParser(packet.src, packet.dst)
    # on first packet
    self.on_packet(packet)

  def on_packet(self, packet):
    if self.is_http is None and packet.body:
      self.is_http = is_request(packet.body)
    ##
    if self.is_http == False:
      return
    ##
    if packet.src == self.client_key:
      send_stream = self.up_stream
      pac_stream = self.down_stream
      pac_type = HttpType.RESPONSE
    else:
      send_stream = self.down_stream
      pac_stream = self.up_stream
      pac_type = HttpType.REQUEST
    ##
    if len(packet.body) > 0:
      send_stream.append_packet(packet)
    ##
    if (packet.flags & TH_SYN):
      pass
    ##
    if (packet.flags & TH_ACK):
      packets = pac_stream.retrieve_packet(packet.ack)
      if packets:
        for pkt in packets:
          self.http_parser.accept(pac_type, pkt.body, pkt.ts)
    ##
    if (packet.flags & TH_FIN):
      send_stream.FIN = True
    ##

  def closed(self):
    return self.up_stream.FIN and self.down_stream.FIN

  def finish(self):
    self.http_parser.finish()

  @staticmethod
  def gen_key(packet):
    if packet.src < packet.dst:
      return packet.src + '-' + packet.dst
    else:
      return packet.dst + '-' + packet.src

  ## def source_key(self): -> packet.src
  ##   return '%s:%d' % (self.source, self.source_port)


class Pcap2Har():

  def __init__(self):
    self.conn_dict = OrderedDict()

  def accept(self,packet):
    key = Connection.gen_key(packet)
    # we already have this conn
    if key in self.conn_dict:
      self.conn_dict[key].on_packet(packet)
      # conn closed.
      if self.conn_dict[key].closed():
        self.conn_dict[key].finish()
        del self.conn_dict[key]
      ##
    # begin tcp connection.
    elif (packet.flags & TH_SYN) and not (packet.flags & TH_ACK):
      self.conn_dict[key] = Connection(packet)
    elif is_request(packet.body):
      # tcp init before capture, we start from a possible http request header.
      self.conn_dict[key] = Connection(packet)
    ##

  def finish(self):
    # finish connection which not close yet
    for conn in self.conn_dict.values():
      conn.finish()
    ##

