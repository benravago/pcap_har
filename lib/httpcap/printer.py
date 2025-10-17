
from .har import *
from .writer import HAR
from .content import HttpType

import math, datetime
import json, base64

def timestamp(ts):
  d, i = math.modf(ts)
  m = datetime.datetime.fromtimestamp(i) + datetime.timedelta(microseconds=(d*1000000))
  return m.isoformat()

def prologue(s):
  a = s.decode().split(' ') # assumes single space separator
  return a if len(a) == 3 else [None,None,None]

def headers(list):
  n = 0
  a = []
  for s in list:
    s = s.decode()
    p = s.find(':')
    if p > 0:
      a.append({ 'name': s[0:p].strip(), 'value': s[p+1:].strip() })
      n += len(s) + 1
  ##
  return n,a

def payload(type, body):
  if not body:
    return None, None
  if not type:
    type = b''
  if type == b'application/json':
    return json.loads(body), 'json'
  elif type.startswith(b'text/'):
    return body.decode(), 'text'
  else:
    return base64.b64encode(body).decode(), 'base64'
  ##

def length(b):
  return len(b) if b else 0

def string(b):
  return b.decode() if b else None

class HttpPrinter():
  def __init__(self):
    self.req = None
    self.resp = None
    return

  def accept(self, type, req, body):
    if type == HttpType.REQUEST:
      self.on_request(req,body)
    else: # == HttpType.RESPONSE
      self.on_response(req,body)

  def on_request(self, req, body):
    method, uri, version = prologue(req.message)
    size, list = headers(req.headers)
    data, note = payload(req.content_type,body)
    self.req = request(
      method = method,
      url = uri,
      httpVersion = version,
      headers = list,
      headersSize = size,
      bodySize = length(body),
      postData = postData(
        mimeType = string(req.content_type),
        text = data,
        comment = note
      )
    )

  def on_response(self, resp, body):
    version, status, text = prologue(resp.status)
    size, list = headers(resp.headers)
    data, note = payload(resp.content_type,body)
    self.resp = response(
      status = status,
      statusText = text,
      httpVersion = version,
      headers = list,
      headersSize = size,
      bodySize = length(body),
      content = content(
        mimeType = string(resp.content_type),
        text = data,
        size = length(body),
        comment = note
      )
    )

  def finish(self, start, end, src, dst):
    if self.req: self.req['comment'] = dst
    if self.resp: self.resp['comment'] = src
    HAR.accept( entry(
      startedDateTime = timestamp(start),
      comment = timestamp(end),
      time = (end - start),
      request = self.req,
      response = self.resp
    ))

