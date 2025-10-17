
## https://github.com/bbayles/pcap-parser

def snap(pkt):
  print('packet ts=%s len=%d' % (pkt.ts, len(pkt.body)))

  print('src %s' % pkt.src)
  print('dst %s' % pkt.dst)

  f = pkt.flags
  s = ''
  if f & 0x01: s += 'FIN '
  if f & 0x02: s += 'SYN '
  if f & 0x04: s += 'RST '
  if f & 0x08: s += 'PUSH '
  if f & 0x10: s += 'ACK '
  if f & 0x20: s += 'URG '

  print('tcp %08x %08x %02x %s' % (pkt.seq, pkt.ack, f, s))

  print('\n'.join(hexdump(pkt.body)))
  print()

def hexdump(src: bytes, bytesPerLine: int = 16, bytesPerGroup: int = 4,sep: str = '.'):
  FILTER = ''.join([(len(repr(chr(x))) == 3) and chr(x) or sep for x in range(256)])
  lines = []
  maxAddrLen = len(hex(len(src)))

  if 8 > maxAddrLen:
    maxAddrLen = 8

  for addr in range(0, len(src), bytesPerLine):
    hexString = ""
    printable = ""

    # The chars we need to process for this line
    chars = src[addr : addr + bytesPerLine]

    # Create hex string
    tmp = ''.join(['{:02X}'.format(x) for x in chars])
    idx = 0
    for c in tmp:
      hexString += c
      idx += 1
      # 2 hex digits per byte.
      if idx % bytesPerGroup * 2 == 0 and idx < bytesPerLine * 2:
        hexString += " "
    # Pad out the line to fill up the line to take up the rightamount of space to line up with a full line.
    hexString = hexString.ljust(bytesPerLine * 2 + int(bytesPerLine* 2 / bytesPerGroup) - 1)

    # create printable string
    tmp = ''.join(['{}'.format((x <= 127 and FILTER[x]) or sep)for x in chars])
    # insert space every bytesPerGroup
    idx = 0
    for c in tmp:
      printable += c
      idx += 1
      # Need to check idx because strip() would also delete genuine spaces that are in the data.
      if idx % bytesPerGroup == 0 and idx < len(chars):
        printable += " "

    lines.append(f'{addr:0{maxAddrLen}X}  {hexString}  |{printable}|')
  return lines

def note(p):
  f = p.flags
  s  = ('U' if f & 0x20 else '.')
  s += ('A' if f & 0x10 else '.')
  s += ('P' if f & 0x08 else '.')
  s += ('R' if f & 0x04 else '.')
  s += ('S' if f & 0x02 else '.')
  s += ('F' if f & 0x01 else '.')
  print('packet %s %s %08x %08x %s %d' % (p.src,p.dst,p.seq,p.ack,s,len(p.body)))

