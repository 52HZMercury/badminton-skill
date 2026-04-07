---
name: badminton_court_booking
description: 用于自动查询西南交大（九里/犀浦）羽毛球场地空闲情况、发起预定并推送结果通知。
version: 1.0.0
author: Agent
---

# 羽毛球场地预约技能 (Badminton Court Booking)

## 🎯 何时使用 (When to use)
当用户提出以下类型的需求时触发本技能：
- "帮我抢明天晚上8点犀浦的羽毛球场地。"
- "预约下周三九里校区6号羽毛球场，时段是19:00到21:00。"
- "检查今天是否有空闲的羽毛球场地并帮我订一个。"

## 🛠️ 依赖与环境变量 (Dependencies)
执行此技能需要以下环境变量或用户上下文信息：
- `USER_TOKEN`: 用户的西南交大体育馆认证 Token。
- `PUSHPLUS_TOKEN`: 用于发送微信通知的 PushPlus Token。

## 📋 执行流程 (Workflow)
Agent 在执行预约任务时，必须严格遵循以下步骤：

1. **参数解析与补全**：
   - 提取目标日期 (`targetDate`)、开始时间 (`startTime`)、结束时间 (`endTime`)。如果用户说是“明天”或“大后天”，请自行计算出 `YYYY-MM-DD` 格式的日期。
   - 读取 `references/venue_mapping.json`，将用户口语化的场地转换为对应的 `fieldId` 和标准 `placeName`。
2. **查询空闲场次 (check_available_sessions)**：
   - 调用 `scripts/booking_tools.py` 中的 `check_available_sessions` 方法，传入所需参数。
   - **重试逻辑**：如果指定的场地（例如8号）没有空闲场次，应按照 1-9 号场地的顺序循环尝试查询，直到获取到非空的 `sessionIds` 列表。
3. **发起预定 (reserve_badminton_court)**：
   - 使用获取到的 `sessionIds` 调用 `reserve_badminton_court` 方法发起预定。
   - 解析返回的状态码，判断是否预约成功。
4. **发送通知 (send_pushplus_notice)**：
   - 根据预定结果（成功或失败），替换 `assets/message_template.txt` 中的变量。
   - 调用 `send_pushplus_notice` 发送最终结果给用户。

## 💡 示例 (Example)
**User**: 帮我定后天晚上20:00-21:00犀浦的8号羽毛球场。
**Agent Thought**: 
1. 计算后天的日期（例如：2026-04-09）。
2. 查表得知犀浦羽毛球馆 fieldId 为 1462412671863504896。
3. 调用 `check_available_sessions` 查询 8号羽毛球。
4. 如果查到 ID，调用 `reserve_badminton_court`。
5. 调用 `send_pushplus_notice` 告知用户预定成功。