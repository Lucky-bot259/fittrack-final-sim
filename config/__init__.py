"""Project configuration package.

Prefer mysqlclient when available. Fall back to PyMySQL for a simpler
Windows-friendly student setup while keeping Django's MySQL backend.
"""

try:
    import MySQLdb  # noqa: F401
except ImportError:
    try:
        import pymysql
    except ImportError:
        pymysql = None

    if pymysql is not None:
        pymysql.install_as_MySQLdb()
