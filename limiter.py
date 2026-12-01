from slowapi import Limiter #как в блэйме
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
