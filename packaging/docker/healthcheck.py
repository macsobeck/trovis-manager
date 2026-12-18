"""Check the authenticated HTTP endpoint from inside the container."""
import base64
import http.client
import os

from app import server_configuration

config = server_configuration(os.environ)
credentials = base64.b64encode(config["credentials"]).decode("ascii")
connection = http.client.HTTPConnection("127.0.0.1", 8791, timeout=3)
try:
    connection.request("GET", "/api/health", headers={
        "Host": config["host"], "Authorization": "Basic " + credentials,
    })
    if connection.getresponse().status != 200:
        raise SystemExit(1)
finally:
    connection.close()
