
def creator(entries=[],comment=None):
  return {
    "log": {
     "version": "1.2",
     "creator": {
      "name": "har.py",
      "version": "0.1",
      "comment": comment
     },
     "entries": entries
    }
  }

def entry(startedDateTime="",time=0,request={},response={},comment=None):
  return {
    "startedDateTime": startedDateTime,
    "time": time,
    "comment": comment,
    "request": request,
    "response": response,
    "cache": {},
    "timings": {}
  }

def request(method="",url="",httpVersion="",headers=[],headersSize=0,postData=None,bodySize=0,comment=None):
  return {
    "method": method,
    "url": url,
    "httpVersion": httpVersion,
    "headers": headers,
    "postData" : postData,
    "headersSize": headersSize,
    "bodySize": bodySize,
    "comment": comment,
    "cookies": [],
    "queryString": []
  }

def response(status="",statusText="",httpVersion="",headers=[],headersSize=0,content={},bodySize=0,comment=None):
  return {
    "status": status,
    "statusText": statusText,
    "httpVersion": httpVersion,
    "headers": headers,
    "content": content,
    "headersSize": headersSize,
    "bodySize": bodySize,
    "comment": comment,
    "cookies": [],
    "redirectURL": ""
  }

def postData(mimeType="",text="",comment=None):
  if not text:
    return None
  return {
    "mimeType": mimeType,
    "text": text,
    "comment": comment,
    "params": []
  }

def content(mimeType="",text="",size=0,comment=None):
  if not text:
    return None
  return {
    "mimeType": mimeType,
    "text": text,
    "size": size,
    "comment": comment
  }


"""

{ "log": {
   "version": "1.2"
   "creator": {
    "name": "har.py"
    "version": "0.1"
    "comment": ""                 -> ?? collection tag/timestamp
   },
   "entries": [
    { "startedDateTime": ""       -> ISO-8601 timestamp of first packet
      "time": 0                   -> ts_end - ts_start
      "comment": ""               -> ?? connection info
      "request": {
        "method": ""              -> parsed request.message line
        "url": ""
        "httpVersion": ""
        "headers": [              -> parsed from request.headers text
         { "name": ""
           "value": ""
         }
        ],
        "postData" : {
          "mimeType": ""          -> request.content_type
          "text" : ""             -> JSON or text or base64 encoded
          "comment": ""           -> ?? if base64 encoded
          "params": []            -> not used
        }
        "headersSize" : 0         -> computed
        "bodySize" : 0            -> computed
        "comment" : ""            -> ?? connection.dst
        "cookies": []             -> not used
        "queryString" : []        -> not used
      },
      "response": {
        "status": 0               -> parsed from response.status line
        "statusText": ""
        "httpVersion": ""
        "headers": [              -> parsed from response.headers text
          ...                     -> see request.headers
        ],
        "content": {
          "mimeType": ""          -> response.content_type
          "text": ""              -> JSON or text or base64 encoded
          "size": 0               -> computed
          "comment": ""           -> ?? if base64 encoded
        },
        "headersSize": 0          -> computed
        "bodySize": 0             -> computed
        "comment": ""             -> ?? connection.src
        "cookies": []             -> not used
        "redirectURL": ""         -> not used
      },
      "cache": {}                 -> not used
      "timings": {}               -> not used
    }
   ]
}}

"""
