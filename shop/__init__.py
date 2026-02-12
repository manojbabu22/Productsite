import pymysql
from django.db.backends.base.base import BaseDatabaseWrapper

# 1. Trick Django into thinking the MySQL driver version is high enough
pymysql.version_info = (2, 2, 1, "final", 0)
pymysql.install_as_MySQLdb()

# 2. Disable the version check that is stopping your migrations
BaseDatabaseWrapper.check_database_version_supported = lambda self: None

from django.db.backends.mysql.base import DatabaseWrapper
DatabaseWrapper.features_class.can_return_columns_from_insert = property(lambda self: False)