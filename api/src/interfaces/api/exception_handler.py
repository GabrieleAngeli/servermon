import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        logger.error('Unhandled exception in view', exc_info=exc)
        response = Response(
            {'detail': 'Internal server error', 'type': type(exc).__name__},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    return response
