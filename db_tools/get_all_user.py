import json
import pymongo
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime

class JSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        elif isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

def get_all_users():

    try:
        # 读取配置文件
        with open('/root/.hydro/config.json', 'r') as f:
            config = json.load(f)

        # 获取 MongoDB URI
        mongo_uri = config['uri']

        # 连接到 MongoDB
        client = MongoClient(mongo_uri)

        # 获取数据库
        db = client.hydro

        # 获取用户集合中的所有用户
        users_collection = db.user
        users = list(users_collection.find({}))

        print(f"成功连接到 MongoDB，共找到 {len(users)} 个用户")

        # 保存用户信息到JSON文件
        with open('all_users.json', 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=2, ensure_ascii=False, cls=JSONEncoder)
        print("用户信息已保存到 all_users.json 文件")

        print("\n用户信息预览:")
        print("-" * 50)

        # 打印前3个用户的详细信息作为预览
        for i, user in enumerate(users[:3], 1):
            print(f"=== 用户 {i} ===")
            for key, value in user.items():
                print(f"{key}: {value}")
            print("-" * 50)

        if len(users) > 3:
            print(f"... 还有 {len(users) - 3} 个用户的信息已保存到JSON文件中")

        return users

    except Exception as e:
        print(f"连接 MongoDB 时出错: {e}")
        return []

    finally:
        if 'client' in locals():
            client.close()

if __name__ == "__main__":
    get_all_users()
