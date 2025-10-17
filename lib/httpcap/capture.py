
from ctypes import *

'''
  1. pcap support constants and functions
'''

PCAP_DEVICE = 'any'

PCAP_ANY         = 2  # interface 'any' adds a 2-byte prefix
PCAP_HEADER_SIZE = PCAP_ANY + 14  # when DLT = 113
PCAP_ERRBUF_SIZE = 256

PCAP_NETMASK_UNKNOWN = 0xffffffff

class timeval(Structure):
  _fields_ = [('tv_sec', c_long),
              ('tv_usec', c_long)]

class pcap_pkthdr(Structure):
  _fields_ = [('ts', timeval),
              ('caplen', c_uint),
              ('len', c_uint)]

class bpf_insn(Structure):
  _fields_ = [('code', c_ushort),
              ('jt', c_ubyte),
              ('jf', c_ubyte),
              ('k', c_ulong)]

class bpf_program(Structure):
  _fields_ = [('bf_len', c_int),
              ('bpf_insn', POINTER(bpf_insn))]

def ip_tcp_port_filter(a):
  return 'ip and tcp and port (' + ' or '.join(a) + ')'

ETHERTYPE_IP = 0x0800

def ether_dhost(b): return b[PCAP_ANY+0:PCAP_ANY+6]
def ether_shost(b): return b[PCAP_ANY+6:PCAP_ANY+12]
def ether_type(b):  return int.from_bytes(b[PCAP_ANY+12:PCAP_ANY+14])

IPPROTO_TCP = b'\x06'

def ip_p(b): return b[PCAP_HEADER_SIZE+9]
def ip_src(b): return b[PCAP_HEADER_SIZE+12:PCAP_HEADER_SIZE+16]
def ip_dst(b): return b[PCAP_HEADER_SIZE+16:PCAP_HEADER_SIZE+20]

def ip_tcp(b): return PCAP_HEADER_SIZE + ((int.from_bytes(b[PCAP_HEADER_SIZE]) & 0x0F) << 2)

def th_sport(a,b): return int.from_bytes(b[a+0:a+2])
def th_dport(a,b): return int.from_bytes(b[a+2:a+4])
def th_seq(a,b): return int.from_bytes(b[a+4:a+8])
def th_ack(a,b): return int.from_bytes(b[a+8:a+12])
def th_flags(a,b): return int.from_bytes(b[a+13])

def tcp_data(a,b): return a + (int.from_bytes(b[a+12]) >> 2)

def cbuf(v):
  if isinstance(v,str): v = v.encode()
  return create_string_buffer(v)

def cstr(p):
  return cast(p,c_char_p).value.decode()

'''
  2. ctypes interface to libpcap functions
'''

_libpcap = cdll.LoadLibrary('libpcap.so.1')

api = globals()

# fn = _libpcap.pcap_open_live
# fn.restype = POINTER(c_void_p)
# fn.argtypes = [c_char_p, c_int, c_int, c_int, c_char_p]
# api['pcap_open'] = fn

fn = _libpcap.pcap_init
fn.restype = c_int
fn.argtypes = [c_int, c_char_p]
api['pcap_init'] = fn

fn = _libpcap.pcap_create
fn.restype = POINTER(c_void_p)
fn.argtypes = [c_char_p, c_char_p]
api['pcap_create'] = fn

fn = _libpcap.pcap_activate
fn.restype = c_int
fn.argtypes = [POINTER(c_void_p)]
api['pcap_activate'] = fn

fn = _libpcap.pcap_close
fn.restype = None
fn.argtypes = [POINTER(c_void_p)]
api['pcap_close'] = fn

fn = _libpcap.pcap_next
fn.restype = POINTER(c_char)
fn.argtypes = [POINTER(c_void_p), POINTER(pcap_pkthdr)]
api['pcap_next'] = fn

fn = _libpcap.pcap_breakloop
fn.restype = None
fn.argtypes = [POINTER(c_void_p)]
api['pcap_breakloop'] = fn

fn = _libpcap.pcap_set_immediate_mode
fn.restype = c_int
fn.argtypes = [POINTER(c_void_p), c_int]
api['pcap_set_immediate_mode'] = fn

fn = _libpcap.pcap_compile
fn.restype = c_int
fn.argtypes = [POINTER(c_void_p), POINTER(bpf_program), c_char_p, c_int, c_uint32]
api['pcap_compile'] = fn

fn = _libpcap.pcap_setfilter
fn.restype = c_int
fn.argtypes = [POINTER(c_void_p), POINTER(bpf_program)]
api['pcap_setfilter'] = fn

fn = _libpcap.pcap_datalink
fn.restype = c_int
fn.argtypes = [POINTER(c_void_p)]
api['pcap_datalink'] = fn

fn = _libpcap.pcap_lib_version
fn.restype = POINTER(c_char)
fn.argtypes = None
api['pcap_lib_version'] = fn

del fn
del api

