from enum import Enum


class ServerEnvironment(str, Enum):
    PRODUCTION = 'production'
    STAGING = 'staging'
    DEVELOPMENT = 'development'


class ServerStatus(str, Enum):
    ONLINE = 'online'
    OFFLINE = 'offline'
    WARNING = 'warning'
    UNKNOWN = 'unknown'
