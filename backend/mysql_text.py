import mysql.connector
from mysql.connector import Error

def test_mysql_connection(host, port, user, password, database=None):
    """测试 MySQL 数据库连接"""
    connection = None
    try:
        # 尝试建立连接（显式指定认证插件）
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            auth_plugin='mysql_native_password'  # 关键参数
        )
        
        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"成功连接到 MySQL 服务器版本: {db_info}")
            
            if database:
                cursor = connection.cursor()
                cursor.execute("SELECT DATABASE()")
                record = cursor.fetchone()
                print(f"当前数据库: {record[0]}")
                cursor.close()
                
            return True
            
    except Error as e:
        print(f"连接 MySQL 服务器时出错: {e}")
        return False
        
    finally:
        if connection and connection.is_connected():
            connection.close()
            print("MySQL 连接已关闭")

if __name__ == "__main__":
    mysql_host = "10.36.33.203"
    mysql_port = 3306
    mysql_user = "acng"
    mysql_password = "729467"
    mysql_database = "mysql"
    
    test_mysql_connection(mysql_host, mysql_port, mysql_user, mysql_password, mysql_database)