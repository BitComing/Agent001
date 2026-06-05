import time
import json


def getTime():    
    return json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())})

