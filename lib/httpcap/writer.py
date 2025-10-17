
from .har import creator

import os, gzip

import threading
import json, datetime


class HarWriter():

  _instance_ = None

  def __new__(cls):
    if (cls._instance_ is None):
      cls._instance_ = super(HarWriter, cls).__new__(cls)
    return cls._instance_

  def __init__(self):
    self.tag = None
    self.ts = None
    self.fn = None
    self.lock = threading.Lock()
    self.n = 0
    return

  def begin(self, tag):
    self.tag = tag;
    self.ts = datetime.datetime.now().isoformat()
    self.fn = self.tag + '_' + self.ts + '.har'
    body = creator(comment=self.fn)
    with self.lock:
      with open(self.fn,'w') as f:
        json.dump(body,f)
    ##

  def accept(self, entry):
    print(self.n,'-',entry['startedDateTime'],entry['request']['url'])
    with self.lock:
      with open(self.fn,'rb+') as f:
        f.seek(-3, os.SEEK_END) # ']}}'
        if self.n: f.write(b',')
        f.write(json.dumps(entry).encode())
        f.write(b']}}')
        self.n += 1
      ##
    ##

  def finish(self):
    print('done:',self.tag, self.ts, self.n)
    return


HAR = HarWriter()

def comment(src,s):
  with open(src, 'rb+') as f:
    f.seek(-2, os.SEEK_END) # '}}'
    f.write(b',"comment":"')
    f.write(s.encode())
    f.write(b'"}}')
  ##

def mk(dst):
  p = dst.rfind('/')
  if p > 0: os.makedirs(dst[0:p])
  return dst

def move(src,dst):
  os.replace(src,mk(dst))
  print('file',src,'moved to',dst)

def compress(src,dst):
  with open(src, 'rb') as r:
    with gzip.open(mk(dst), 'wb') as w:
      w.write(r.read())
  ##

