
class HttpType():
  REQUEST = 0
  RESPONSE = 1

_methods = {b'GET', b'POST', b'PUT', b'DELETE', b'HEAD', b'TRACE', b'OPTIONS', b'PATCH'}

"""
  judge if is http request by the first line
"""
def is_request(body):
  idx = body.find(b' ')
  if idx < 0: return False
  method = body[0:idx]
  return method in _methods

"""
  judge if is http response by http status line
"""
def is_response(body):
    return body.startswith(b'HTTP/')

"""
  get a header key/value pair
"""
def parse_http_header(header):
  header = header.strip()
  idx = header.find(b':')
  if idx < 0:
    return None, None
  else:
    return header[0:idx].strip(), header[idx + 1:].strip()

class Compress():
  IDENTITY = 0  # No transformation is used. This is the default value for content coding.
  GZIP = 1
  DEFLATE = 2

def get_compress_type(content_encoding):
  content_encoding = content_encoding.strip()
  if content_encoding == b'gzip':
    return Compress.GZIP
  elif content_encoding == b'deflate':
    return Compress.DEFLATE
  else:
    # there are others compress token, just process the most common two now.
    return Compress.IDENTITY

