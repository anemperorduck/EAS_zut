import mysql.connector
from mysql.connector import Error

def create_database():
    """创建MySQL数据库"""
    connection = None
    try:
        # 连接到MySQL服务器（不指定数据库）
        connection = mysql.connector.connect(
            host="localhost",
            port=3306,
            user="acng",
            password="729467",
            auth_plugin='mysql_native_password'
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # 创建数据库
            database_name = "campus_system"
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print(f"数据库 '{database_name}' 创建成功或已存在")
            
            # 使用数据库
            cursor.execute(f"USE {database_name}")
            print(f"已切换到数据库 '{database_name}'")
            
            cursor.close()
            return True
            
    except Error as e:
        print(f"创建数据库时出错: {e}")
        return False
        
    finally:
        if connection and connection.is_connected():
            connection.close()
            print("MySQL 连接已关闭")

if __name__ == "__main__":
    print("开始初始化MySQL数据库...")
    if create_database():
        print("数据库初始化完成！")
        print("现在可以运行 Flask 应用了：python app.py")
    else:
        print("数据库初始化失败！") 