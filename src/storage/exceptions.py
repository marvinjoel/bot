
class StorageError(Exception):
    """Excepción base para errores de almacenamiento."""
    pass


class ConnectionError(StorageError):
    """Error al conectar con el almacenamiento."""
    pass


class DataValidationError(StorageError):
    """Error al validar datos."""
    pass