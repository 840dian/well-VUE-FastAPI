import json
import os
import time
from typing import List, Dict, Any, Optional, Union
from backend.models.models import User, Well, Monitor
from datetime import datetime

# 生成格式化时间
def get_formatted_time() -> str:
    now = datetime.now()
    return now.strftime("%Y/%m/%d %H:%M:%S")

# 数据文件路径
USER_DATA_FILE = "data/users.json"
WELL_DATA_FILE = "data/wells.json"
MONITOR_DATA_FILE = "data/monitors.json"

# 确保数据目录存在
os.makedirs(os.path.dirname(USER_DATA_FILE), exist_ok=True)
os.makedirs(os.path.dirname(WELL_DATA_FILE), exist_ok=True)
os.makedirs(os.path.dirname(MONITOR_DATA_FILE), exist_ok=True)

# 通用数据操作类
class DataManager:
    @staticmethod
    def load_data(file_path: str) -> List[Dict]:
        if not os.path.exists(file_path):
            return []
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"加载数据错误: {str(e)}")
            return []
    
    @staticmethod
    def save_data(data: List[Dict], file_path: str) -> bool:
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存数据错误: {str(e)}")
            return False

# 用户数据管理
class UserManager:
    @staticmethod
    def get_all_users() -> List[User]:
        data = DataManager.load_data(USER_DATA_FILE)
        return [User(**user) for user in data]
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        users = UserManager.get_all_users()
        for user in users:
            if user.id == user_id:
                return user
        return None
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[User]:
        users = UserManager.get_all_users()
        for user in users:
            if user.username == username:
                return user
        return None
    
    @staticmethod
    def add_user(user: User) -> bool:
        users = DataManager.load_data(USER_DATA_FILE)
        user_dict = user.dict()
        users.append(user_dict)
        return DataManager.save_data(users, USER_DATA_FILE)
    
    @staticmethod
    def update_user(user: User) -> bool:
        users = DataManager.load_data(USER_DATA_FILE)
        for i, u in enumerate(users):
            if u["id"] == user.id:
                users[i] = user.dict()
                return DataManager.save_data(users, USER_DATA_FILE)
        return False
    
    @staticmethod
    def delete_user(user_id: int) -> bool:
        users = DataManager.load_data(USER_DATA_FILE)
        users = [u for u in users if u["id"] != user_id]
        return DataManager.save_data(users, USER_DATA_FILE)
    
    @staticmethod
    def get_next_id() -> int:
        users = DataManager.load_data(USER_DATA_FILE)
        if not users:
            return 1
        return max(u["id"] for u in users) + 1

# 井盖数据管理
class WellManager:
    @staticmethod
    def get_all_wells() -> List[Well]:
        data = DataManager.load_data(WELL_DATA_FILE)
        return [Well(**well) for well in data]
    
    @staticmethod
    def get_well_by_id(well_id: int) -> Optional[Well]:
        wells = WellManager.get_all_wells()
        for well in wells:
            if well.id == well_id:
                return well
        return None
    
    @staticmethod
    def add_well(well: Well) -> bool:
        wells = DataManager.load_data(WELL_DATA_FILE)
        well_dict = well.dict()
        wells.append(well_dict)
        return DataManager.save_data(wells, WELL_DATA_FILE)
    
    @staticmethod
    def update_well(well: Well) -> bool:
        wells = DataManager.load_data(WELL_DATA_FILE)
        for i, w in enumerate(wells):
            if w["id"] == well.id:
                wells[i] = well.dict()
                return DataManager.save_data(wells, WELL_DATA_FILE)
        return False
    
    @staticmethod
    def delete_well(well_id: int) -> bool:
        wells = DataManager.load_data(WELL_DATA_FILE)
        wells = [w for w in wells if w["id"] != well_id]
        return DataManager.save_data(wells, WELL_DATA_FILE)
    
    @staticmethod
    def get_next_id() -> int:
        wells = DataManager.load_data(WELL_DATA_FILE)
        if not wells:
            return 1
        return max(w["id"] for w in wells) + 1
    
    @staticmethod
    def get_wells_pagination(page: int = 1, size: int = 10) -> Dict[str, Any]:
        wells = DataManager.load_data(WELL_DATA_FILE)
        total = len(wells)
        start_idx = (page - 1) * size
        end_idx = start_idx + size
        return {
            "total": total,
            "items": wells[start_idx:end_idx],
            "page": page,
            "size": size
        }

# 监测数据管理
class MonitorManager:
    @staticmethod
    def get_all_monitors() -> List[Monitor]:
        data = DataManager.load_data(MONITOR_DATA_FILE)
        return [Monitor(**monitor) for monitor in data]
    
    @staticmethod
    def get_monitor_by_id(monitor_id: int) -> Optional[Monitor]:
        monitors = MonitorManager.get_all_monitors()
        for monitor in monitors:
            if monitor.id == monitor_id:
                return monitor
        return None
    
    @staticmethod
    def add_monitor(monitor: Monitor) -> bool:
        monitors = DataManager.load_data(MONITOR_DATA_FILE)
        monitor_dict = monitor.dict()
        monitors.append(monitor_dict)
        return DataManager.save_data(monitors, MONITOR_DATA_FILE)
    
    @staticmethod
    def update_monitor(monitor: Monitor) -> bool:
        monitors = DataManager.load_data(MONITOR_DATA_FILE)
        for i, m in enumerate(monitors):
            if m["id"] == monitor.id:
                monitors[i] = monitor.dict()
                return DataManager.save_data(monitors, MONITOR_DATA_FILE)
        return False
    
    @staticmethod
    def delete_monitor(monitor_id: int) -> bool:
        monitors = DataManager.load_data(MONITOR_DATA_FILE)
        monitors = [m for m in monitors if m["id"] != monitor_id]
        return DataManager.save_data(monitors, MONITOR_DATA_FILE)
    
    @staticmethod
    def get_next_id() -> int:
        monitors = DataManager.load_data(MONITOR_DATA_FILE)
        if not monitors:
            return 1
        return max(m["id"] for m in monitors) + 1
    
    @staticmethod
    def get_monitors_pagination(page: int = 1, size: int = 10) -> Dict[str, Any]:
        monitors = DataManager.load_data(MONITOR_DATA_FILE)
        total = len(monitors)
        start_idx = (page - 1) * size
        end_idx = start_idx + size
        return {
            "total": total,
            "items": monitors[start_idx:end_idx],
            "page": page,
            "size": size
        } 