# scripts/booking_tools.py
import requests
from datetime import datetime
from typing import List, Dict, Any
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def check_available_sessions(token: str, fieldId: int, targetDate: str, startTime: str, endTime: str, placeName: str) -> \
List[str]:
    """查询指定时间段和场地的可用场次ID"""
    url = "https://zhcg.swjtu.edu.cn/onesports-gateway/wechat-c/api/wechat/memberBookController/weChatSessionsList"
    payload = {
        "fieldId": fieldId,
        "isIndoor": "",
        "placeTypeId": "",
        "searchDate": targetDate,
        "sportTypeId": "2"
    }
    headers = {'Content-Type': 'application/json', 'X-UserToken': token, 'token': token}

    try:
        response = requests.post(url, json=payload, headers=headers, verify=False)
        sessions_data = response.json()
        if isinstance(sessions_data, dict) and sessions_data.get("code") == 500:
            return []

        matching_sessions = []
        for outer_list in sessions_data:
            for session in outer_list:
                if (session.get("openDate") == targetDate and
                        (session.get("openStartTime") == startTime or session.get("openEndTime") == endTime) and
                        session.get("placeName") == placeName and
                        session.get("sessionsStatus") == "NO_RESERVED"):
                    matching_sessions.append(session.get("id"))
        return matching_sessions
    except Exception as e:
        print(f"查询失败: {str(e)}")
        return []


def reserve_badminton_court(token: str, sessionIds: List[str], fieldId: int, targetDate: str, placeName: str) -> Dict[
    str, Any]:
    """根据查询到的场次ID发起预定"""
    if not sessionIds:
        return {"status": "error", "message": "sessionIds为空"}

    url = "https://zhcg.swjtu.edu.cn/onesports-gateway/business-service/orders/weChatSessionsReserve"
    use_date_obj = datetime.strptime(targetDate, "%Y-%m-%d")
    timestamp_ms = int(use_date_obj.timestamp() * 1000)
    fieldName = "九里羽毛球1-6号" if fieldId == 1462312540799516672 else "犀浦室内羽毛球馆"

    payload = {
        "number": 2,
        "orderUseDate": timestamp_ms,
        "requestsList": [{"sessionsId": session_id} for session_id in sessionIds],
        "fieldName": fieldName,
        "fieldId": fieldId,
        "siteName": placeName,
        "sportTypeName": "羽毛球",
        "sportTypeId": "2"
    }
    headers = {'Content-Type': 'application/json', 'X-UserToken': token, 'token': token}

    try:
        response = requests.post(url, json=payload, headers=headers, verify=False)
        return {"status_code": response.status_code, "response_data": response.json()}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def send_pushplus_notice(push_token: str, content: str) -> bool:
    """发送 PushPlus 通知"""
    title = "场馆预约通知"
    url = f"http://www.pushplus.plus/send?token={push_token}&title={title}&content={content}&template=html"
    try:
        response = requests.get(url, timeout=10)
        return response.status_code == 200
    except Exception:
        return False