import multiprocessing
import os

# Número de workers
workers = multiprocessing.cpu_count() * 2 + 1

# Configuración de workers
worker_class = 'sync'
worker_connections = 1000
timeout = 120
keepalive = 5

# Configuración de logging
accesslog = '-'
errorlog = '-'
loglevel = 'info'

# Configuración de seguridad
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190

# Configuración de SSL (si es necesario)
# keyfile = '/path/to/keyfile'
# certfile = '/path/to/certfile'

# Configuración de bind
bind = '0.0.0.0:8080'

# Configuración de preload
preload_app = True

# Configuración de graceful timeout
graceful_timeout = 120

# Configuración de max requests
max_requests = 1000
max_requests_jitter = 50

def post_fork(server, worker):
    server.log.info("Worker spawned (pid: %s)", worker.pid)

def pre_fork(server, worker):
    pass

def pre_exec(server):
    server.log.info("Forked child, re-executing.")

def when_ready(server):
    server.log.info("Server is ready. Spawning workers")

def worker_int(worker):
    worker.log.info("worker received INT or QUIT signal")

def worker_abort(worker):
    worker.log.info("worker received SIGABRT signal") 