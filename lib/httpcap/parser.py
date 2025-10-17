
from collections import defaultdict

from .content import *
from .reader import DataReader
from .printer import HttpPrinter


class HttpRequest():
  def __init__(self):
    self.message = b''
    self.headers = None
    self.chunked = False
    self.content_length = 0
    self.content_type = None

class HttpResponse():
  def __init__(self):
    self.status = b''
    self.headers = None
    self.chunked = False
    self.content_length = 0
    self.content_type = None
    self.connection_close = False

"""
  parse http req & resp
"""
class HttpParser():

  def __init__(self, src, dst):
    self.is_http = False
    self.cur_type = None
    self.cur_data = None
    self.src = src
    self.dst = dst
    self.ts_start = None
    self.ts_end = None
    self.processor = HttpPrinter()

  def accept(self, http_type, data, ts):
    if not self.ts_start:
      self.ts_start = ts
      self.begin(http_type, data)
    ##
    self.ts_end = ts
    if not self.is_http:
      return
    ##
    # still current http request/response
    if self.cur_type == http_type:
      self.cur_data.append(data)
      return
    ##
    if self.cur_data is not None:
      reader = DataReader(self.cur_data)
      if self.cur_type == HttpType.REQUEST:
        self.read_request(reader)
      elif self.cur_type == HttpType.RESPONSE:
        self.read_response(reader)
      ##
    ##
    self.cur_type = http_type
    # new http request/response
    self.cur_data = []
    self.cur_data.append(data)

  def begin(self, http_type, data):
    if not is_request(data) or http_type != HttpType.REQUEST:
      # not a http request
      self.is_http = False
    else:
      self.is_http = True
    ##

  def finish(self):
    # if still have unprocessed data
    if self.cur_data:
      self.flush()
    ##
    if self.ts_start:
      self.processor.finish(self.ts_start, self.ts_end, self.src, self.dst)
    else:
      print('bogus',self)

  def flush(self):
    reader = DataReader(self.cur_data)
    if self.cur_type == HttpType.REQUEST:
      self.read_request(reader)
    elif self.cur_type == HttpType.RESPONSE:
      self.read_response(reader)
    ##

  """
    read and output one http request.
  """
  def read_request(self, reader):
    req = self.read_request_headers(reader)
    if req is None:
      # read header error, we skip all data.
      reader.skip_all()
      return
    ##
    # deal with body
    if not req.chunked:
      content = reader.read(req.content_length)
    else:
      content = self.read_chunked_body(reader)
    ##
    self.processor.accept(HttpType.REQUEST, req, content)

  """
    read and output one http response
  """
  def read_response(self, reader):
    resp = self.read_response_headers(reader)
    if resp is None:
      reader.skip_all()
      return
    ##
    # read body
    if not resp.chunked:
      if resp.content_length == 0:
        if resp.connection_close:
          # we can't get content length,
          # so assume it till the end of data.
          resp.content_length = 10000000
        else:
          # we can't get content length, and is not a chunked body,
          # we cannot do nothing, just read all data.
          resp.content_length = 10000000
        ##
      ##
      content = reader.read(resp.content_length)
    else:
      content = self.read_chunked_body(reader)
    ##
    self.processor.accept(HttpType.RESPONSE, resp, content)

  """
    read & parse http request
  """
  def read_request_headers(self, reader):
    line = reader.read_line()
    if line is None:
      return None
    ##
    line = line.strip()
    if not is_request(line):
      return None
    ##
    req = HttpRequest()
    req.message = line
    req.headers, h = self.read_headers(reader)
    if b'content-type' in h:
      req.content_type = h[b'content-type']
    ##
    if b'content-length' in h:
      req.content_length = int(h[b'content-length'])
    ##
    if b'transfer-encoding' in h and b'chunked' in h[b'transfer-encoding']:
      req.chunked = True
    ##
    return req

  """
    read & parse http response
  """
  def read_response_headers(self, reader):
    line = reader.read_line()
    if line is None:
      return line
    ##
    line = line.strip()
    if not is_response(line):
      return None
    ##
    resp = HttpResponse()
    resp.status = line
    resp.headers, h = self.read_headers(reader)
    if b'content-type' in h:
      resp.content_type = h[b'content-type']
    ##
    if b'content-length' in h:
      resp.content_length = int(h[b'content-length'])
    ##
    if b'transfer-encoding' in h and b'chunked' in h[b'transfer-encoding']:
      resp.chunked = True
    ##
    resp.connection_close = (h[b'connection'] == b'close')
    return resp

  """
    read http headers
  """
  def read_headers(self, reader):
    lines = []
    headers = defaultdict(str)
    while True:
      line = reader.read_line()
      if line is None:
        break
      ##
      line = line.strip()
      if not line:
        break
      ##
      lines.append(line)
      key, value = parse_http_header(line)
      if key is None:
        # incorrect headers.
        continue
      ##
      headers[key.lower()] = value
    ##
    return lines, headers

  """
    read chunked body
  """
  def read_chunked_body(self, reader, skip=False):
    result = []
    # read a chunk per loop
    while True:
      # read chunk size line
      cline = reader.read_line()
      if cline is None:
        # error occurred.
        if not skip:
          return b''.join(result)
        else:
          return
        ##
      ##
      chunk_size_end = cline.find(b';')
      if chunk_size_end < 0:
        chunk_size_end = len(cline)
        # skip chunk extension
      ##
      chunk_size_str = cline[0:chunk_size_end]
      # the last chunk
      if chunk_size_str[0] == b'0':
        # chunk footer header
        # TODO: handle additional http headers.
        while True:
          cline = reader.read_line()
          if cline is None or len(cline.strip()) == 0:
            break
          ##
        ##
        if not skip:
          return b''.join(result)
        else:
          return
          # chunk size
        ##
      chunk_size_str = chunk_size_str.strip()
      try:
        chunk_len = int(chunk_size_str, 16)
      except:
        return b''.join(result)
      ##
      data = reader.read(chunk_len)
      if data is None:
        # skip all
        # error occurred.
        if not skip:
          return b''.join(result)
        else:
          return
        ##
      ##
      if not skip:
        result.append(data)
      ##
      # a CR-LF to end this chunked response
      reader.read_line()
    ##

