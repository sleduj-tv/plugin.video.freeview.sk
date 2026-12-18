import xbmc
from resources.lib import prima_server

server = prima_server.start()
if server:
    monitor = xbmc.Monitor()
    while not monitor.waitForAbort(2):
        pass
    server.shutdown()
    server.server_close()
